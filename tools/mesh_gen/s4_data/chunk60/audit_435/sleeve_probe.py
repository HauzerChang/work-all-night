# chunk435 r4:sleeve_left 13 個真序 leftover 孔逐孔歸前件 → 只跑 AC12v(s4_gap_band)看 sleeve_left 帶 voteC(chunk432:整件收 .611→.701 > .65 ❌)
# python audit_435/sleeve_probe.py <layers> <judge.json> <spine.json> <setup_dir> <out.json>
import sys, json, subprocess, os
L, JF, SJ, SD, OUT = sys.argv[1:6]; T = '/tmp/sp435'
J = [r for r in json.load(open(JF)) if r['part'] == 'sleeve_left' and r['verdict'] == 'leftover']
def ac12v(lay):
    subprocess.run(['python', 'tools/mesh_gen/s4_gap_band.py', lay, SJ, '--json', T + '_g.json'], capture_output=True, check=True)
    g = json.load(open(T + '_g.json')); bs = [b for b in g['bands'] if b['C'] == 'sleeve_left' and b.get('voteC') is not None]
    return g['AC12v'], max(b['voteC'] for b in bs), {f"{b['P']}@{b['bbox'][0]},{b['bbox'][1]}": b['voteC'] for b in bs}
base = ac12v(L); print('base', base[0], base[1]); res = {'base': base, 'holes': []}
for h in J + [None]:
    sel = J if h is None else [h]; json.dump(sel, open(T + '_j.json', 'w'))
    subprocess.run(['python', 'tools/mesh_gen/s4_pinhole_reown.py', L, T + '_L', '--parts', 'sleeve_left', '--max', '40', '--visible-only',
                    '--spine', SJ, '--setup-dir', SD, '--judge', T + '_j.json'], capture_output=True, check=True)
    rep = json.load(open(T + '_L/pinhole_reown.json'))['sleeve_left']; r = ac12v(T + '_L')
    d = {k: round(v - base[2].get(k, v), 3) for k, v in r[2].items() if abs(v - base[2].get(k, v)) > 1e-3}
    row = dict(hole='ALL' if h is None else h['xy'], px=rep['px'], AC12v=r[0], maxvote=r[1], dvote=d); res['holes'].append(row); print(row)
json.dump(res, open(OUT, 'w'), indent=1)
