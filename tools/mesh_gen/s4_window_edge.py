"""S4 chunk403 (g2):幀相依底墊件時窗邊緣「閃縫」稽核(AC3w)。
輸入:候選與 REF 的高密(例 8×)PER_SLOT 渲染目錄 + 候選 cfg(slot_vis)+ 動畫名 + 時長。
  對 cfg slot_vis 中屬本動畫的每個開/關 key,取其邊緣兩側 ±W 高密幀:
  - edge 行:k、t、cand core_max、ref core_max、此刻可見的時窗件
  - flash  := 邊緣 ±W 內某幀 cand core_max ≥ --abs-ok(25)且 > ref + --tol-inc(5)(時窗件開/關比 REF 更差 = 開太晚/關太早)
  - spike  := 單幀尖峰 cand ≥ abs-ok 且 > max(前後相鄰高密幀)+ tol-inc(1 高密幀以下的孤立閃縫,不論 REF)
  AC3w := 無 flash(spike 只報告;REF 也有的舊尖峰另列)
python tools/mesh_gen/s4_window_edge.py <cand_fr> <ref_fr> --cfg cfg.json --anim Tail_Swish --dur 2.0 [--win 2] [--json out]"""
import argparse, json, os, subprocess, sys, tempfile
ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('ref'); ap.add_argument('--cfg', required=True)
ap.add_argument('--anim', required=True); ap.add_argument('--dur', type=float, required=True); ap.add_argument('--win', type=int, default=2)
ap.add_argument('--abs-ok', type=int, default=25); ap.add_argument('--tol-inc', type=int, default=5); ap.add_argument('--json'); a = ap.parse_args()
H = os.path.dirname(os.path.abspath(__file__)); td = tempfile.mkdtemp(prefix='wedge_')
def pocket(d, tag):
    c = os.path.join(d, 'ac3p_dense.json')
    if not os.path.exists(c):
        r = subprocess.run([sys.executable, f'{H}/s4_seam_pocket.py', d, '--json', c], capture_output=True, text=True)
        if r.returncode: sys.exit(f'FAIL seam_pocket {d}: {r.stderr[-600:]}')
    return json.load(open(c))
C, R = pocket(a.cand, 'c'), pocket(a.ref, 'r')
if len(C['frames']) != len(R['frames']): sys.exit('幀數不符')
n = len(C['frames']) - 1; cm = [f['core_max'] for f in C['frames']]; rm = [f['core_max'] for f in R['frames']]
def at(fr):
    top = next((x for x in fr['comps'] if not x['pocket']), None); return [top['cx'], top['cy']] if top else None
vis = json.load(open(a.cfg)).get('slot_vis', {})
keys = [(s, t, on) for s, v in vis.items() for t, on in v.get(a.anim, [])]
def visible(k):
    t = a.dur * k / n; out = []
    for s, v in vis.items():
        st = v.get('setup', True)
        for kt, on in sorted(v.get(a.anim, [])):
            if kt <= t + 1e-9: st = on
        if st and a.anim in v: out.append(s)
    return out
edges = []; flash = []
for s, t, on in sorted(keys, key=lambda x: x[1]):
    k0 = t / a.dur * n; ks = range(max(0, int(k0) - a.win + 1), min(n, int(k0) + a.win) + 1); rows = []
    for k in ks:
        rows.append([k, round(a.dur * k / n, 4), cm[k], rm[k], visible(k)])
        if cm[k] >= a.abs_ok and cm[k] > rm[k] + a.tol_inc:
            flash.append({'slot': s, 'key_t': t, 'on': on, 'k': k, 'core_max': cm[k], 'ref': rm[k], 'at': at(C['frames'][k])})
    edges.append({'slot': s, 'key_t': t, 'on': on, 'k_key': round(k0, 2), 'rows': rows})
spk = []
for k in range(1, n):
    if cm[k] >= a.abs_ok and cm[k] > max(cm[k - 1], cm[k + 1]) + a.tol_inc:
        spk.append({'k': k, 't': round(a.dur * k / n, 4), 'core_max': cm[k], 'nb': max(cm[k - 1], cm[k + 1]), 'ref': rm[k],
                    'ref_spike': rm[k] >= a.abs_ok and rm[k] > max(rm[k - 1], rm[k + 1]) + a.tol_inc, 'at': at(C['frames'][k])})
rep = {'anim': a.anim, 'n_frames': n + 1, 'AC3w': not flash, 'flash': flash, 'spikes': spk, 'n_spikes_new': sum(not s['ref_spike'] for s in spk),
       'core_sum': C['core_sum'], 'ref_core_sum': R['core_sum'], 'core_max': max(cm), 'ref_core_max': max(rm), 'edges': edges}
s = json.dumps(rep, ensure_ascii=False)
if a.json: open(a.json, 'w').write(s)
print(s)
