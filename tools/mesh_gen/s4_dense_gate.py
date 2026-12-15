"""S4 chunk401 (e):密取樣回歸閘 AC3d / AC14d —— 防「時窗/曲線改動在 24 幀取樣之間圍出新孔/外漏」(chunk400 教訓 2)。
輸入:候選與 REF 各一個「密取樣」PER_SLOT 渲染目錄(同動畫、同幀數,例 Swish 96 幀;s4_rig_render.js N=4×常規)。
  AC3d  := 每密幀 core_max(s4_seam_pocket 的 AC3p 核心塊)滿足  cand ≤ ref + --tol-inc(5)  或  cand < --abs-ok(25)
  AC14d := 每底墊件(cfg underlay)每密幀 外漏超量(s4_underlay_leak --ref --interior-ok)≤ --tol-leak(20)
  hidden_between(只報告):非取樣密幀 core_max ≥25 且 > 相鄰取樣幀 +5 的塊(REF 也有的舊隱藏孔,相對閘看不到)
  aligned := 密幀 i·step 與常規幀 i 的 core 相等(--regular <24 幀 ac3p.json>,選填)→ 自我一致性檢查(密渲染 = 同一 pipeline)
python tools/mesh_gen/s4_dense_gate.py <cand_fr> <ref_fr> --order a,b,... [--underlay u1,u2] [--regular ac3p.json --step 4] [--json out]"""
import argparse, json, os, subprocess, sys, tempfile
ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('ref'); ap.add_argument('--order', required=True)
ap.add_argument('--underlay', default=''); ap.add_argument('--tol-inc', type=int, default=5); ap.add_argument('--abs-ok', type=int, default=25)
ap.add_argument('--tol-leak', type=int, default=20); ap.add_argument('--regular'); ap.add_argument('--step', type=int, default=4)
ap.add_argument('--json')
# chunk418 (f2):--fp-src 傳給 s4_underlay_leak(AC14d 足跡排除,s4_fp_zone 驗歸因;失效退回原判)
ap.add_argument('--fp-src', default=''); a = ap.parse_args()
H = os.path.dirname(os.path.abspath(__file__)); td = tempfile.mkdtemp(prefix='dense_')
def run(args):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    if r.returncode: sys.exit(f'FAIL {args[0]}: {r.stderr[-800:]}')
def pocket(d, tag, extra=()):
    out = f'{td}/{tag}_ac3p.json'; run([f'{H}/s4_seam_pocket.py', d, '--json', out] + list(extra)); return json.load(open(out))
# chunk419 (f2b):AC3d 也吃 --fp-src(cand 的 core 以 s4_seam_pocket --ref --fp-src 歸因;失效 = 原判)
C, R = pocket(a.cand, 'c', ['--ref', a.ref, '--fp-src', a.fp_src] if a.fp_src else []), pocket(a.ref, 'r')
if len(C['frames']) != len(R['frames']): sys.exit(f"幀數不符 cand {len(C['frames'])} ref {len(R['frames'])}")
rows = []; bad = []
for c, r in zip(C['frames'], R['frames']):
    cm, rm = c['core_max'], r['core_max']; ok = cm <= rm + a.tol_inc or cm < a.abs_ok
    top = next((x for x in c['comps'] if not x['pocket']), None)
    rows.append([c['f'], cm, rm]);
    if not ok: bad.append({'f': c['f'], 'core_max': cm, 'ref_core_max': rm, 'between': c['f'] % a.step != 0, 'at': [top['cx'], top['cy']] if top else None})
rep = {'n_frames': len(rows), 'core_sum': C['core_sum'], 'ref_core_sum': R['core_sum'], 'AC3d': not bad, 'AC3d_fail': bad,
       'worst_inc': max((c - r for _, c, r in rows), default=0), 'per_frame': rows}
# 只報告(非閘,REF 也有的舊孔):取樣之間的隱藏孔 = 非取樣密幀 core_max ≥ abs-ok 且 > 相鄰兩取樣幀較大者 + tol-inc(chunk401 v57 四動畫皆有,v56 同)
cm = {f: c for f, c, _ in rows}; hid = []
for c in C['frames']:
    f = c['f']
    if f % a.step == 0: continue
    nb = max(cm.get(f // a.step * a.step, 0), cm.get(f // a.step * a.step + a.step, 0))
    if c['core_max'] >= a.abs_ok and c['core_max'] > nb + a.tol_inc:
        top = next((x for x in c['comps'] if not x['pocket']), None); hid.append({'f': f, 'core_max': c['core_max'], 'nb_max': nb, 'at': [top['cx'], top['cy']] if top else None})
if 'fp' in C:
    rep['fp'] = {k: C['fp'][k] for k in ('valid', 'reason', 'a_out', 'b_out', 'fp_px_max', 'raw_core_sum')}
    rep['fp']['raw_AC3d'] = all(c['core_max_raw'] <= r['core_max'] + a.tol_inc or c['core_max_raw'] < a.abs_ok for c, r in zip(C['frames'], R['frames']))
rep['hidden_between'] = hid; rep['hidden_max'] = max((h['core_max'] for h in hid), default=0)
if a.regular:
    g = json.load(open(a.regular)); reg = {x['f']: x['core'] for x in g['frames']}
    mis = [f for f, *_ in rows if f % a.step == 0 and f // a.step in reg and C['frames'][f]['core'] != reg[f // a.step]]
    rep['aligned'] = not mis; rep['aligned_mismatch'] = mis
leak = {}
for u in [x for x in a.underlay.split(',') if x]:
    out = f'{td}/leak_{u}.json'
    run([f'{H}/s4_underlay_leak.py', a.cand, '--part', u, '--order', a.order, '--interior-ok', '--ref', a.ref, '--tol', str(a.tol_leak), '--json', out] + (['--fp-src', a.fp_src] if a.fp_src else []))
    j = json.load(open(out)); ex = j['excess']; mx = max(ex) if ex else 0
    leak[u] = {'AC14d': mx <= a.tol_leak, 'max_excess': mx, 'at': ex.index(mx) if ex else None, 'sum': j['sum'], 'ref_sum': j['ref_sum']}
    if 'fp' in j: leak[u]['fp'] = {k: j['fp'][k] for k in ('valid', 'reason', 'a_out', 'b_out', 'u_new_out', 'fp_px_max', 'raw_excess_max', 'raw_AC14u')}
rep['underlay'] = leak; rep['AC14d'] = all(v['AC14d'] for v in leak.values())
if a.json: json.dump(rep, open(a.json, 'w'), indent=1)
print(json.dumps({k: v for k, v in rep.items() if k != 'per_frame'}))
