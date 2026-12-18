# chunk435 r5:sleeve_left leftover 孔子集 → AC5w(ring,pad 預設 + 40)快速探測(曝光快取取 v84 全閘 /tmp/w84/final;只換 layers)
# python audit_435/sleeve_ac5w_probe.py <layers_v83> <judge.json> <spine> <setup_dir> <out.json>
import sys, json, subprocess, itertools
L, JF, SJ, SD, OUT = sys.argv[1:6]; T = '/tmp/sw435'
J = [r for r in json.load(open(JF)) if r['part'] == 'sleeve_left' and r['verdict'] == 'leftover']
def run(sel, tag):
    json.dump(sel, open(T + '_j.json', 'w'))
    subprocess.run(['python', 'tools/mesh_gen/s4_pinhole_reown.py', L, T + '_L', '--parts', 'sleeve_left', '--max', '40', '--visible-only',
                    '--spine', SJ, '--setup-dir', SD, '--judge', T + '_j.json'], capture_output=True, check=True)
    out = {}
    for pad in (None, '40'):
        cmd = ['python', 'tools/mesh_gen/s4_weird_fill.py', T + '_L', 'assets/jiuwei_yanlian_char_crop.png', '/tmp/w84/final', '--exp-cache', '/tmp/w84/final/expc_ac5w', '--json', T + '_w.json']
        if pad: cmd += ['--ring-pad', pad]
        subprocess.run(cmd, capture_output=True, check=True); r = json.load(open(T + '_w.json'))
        out['p' + (pad or 'd')] = (r['AC5w'], r['worst'], r['worst_blob'], r['sum_weird_exp'])
    subprocess.run(['python', 'tools/mesh_gen/s4_gap_band.py', T + '_L', SJ, '--json', T + '_g.json'], capture_output=True, check=True)
    out['AC12v'] = json.load(open(T + '_g.json'))['AC12v']
    row = dict(tag=tag, px=sum(h['px'] for h in sel), **out); print(row); return row
rows = [run([], 'none'), run(J, 'ALL')]
for h in J: rows.append(run([x for x in J if x is not h], f"ALL-{h['xy']}"))
json.dump(rows, open(OUT, 'w'), indent=1)
