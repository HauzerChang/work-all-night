# chunk434 (p3) r3:chunk428 crack_reown 用舊畫序合成色填的像素 → 改填真畫序「本件之後(更後)全部」合成色(含 rest_*)
# 目標像素 = 真渲染 setup(REF 版 vs IN 版)差 >8 且 REF α≥250(REF 本就不透底 → 應保持 REF 外觀);REF α<250 的(透底修補)保留。
# python recolor_true.py <layers_in> <layers_out> <spine.json> <setup_slots_dir(IN 版)> <ref_setup.png> <in_setup.png>
import sys, os, json, shutil, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_draw_order import spine_order, spine_slots, comp_stack
Li, Lo, SJ, SD, RS, IS = sys.argv[1:7]
if os.path.exists(Lo): shutil.rmtree(Lo)
shutil.copytree(Li, Lo)
man = json.load(open(os.path.join(Lo, 'manifest.json'))); sj = json.load(open(SJ)); parts = spine_order(man, sj)
R = cv2.imread(RS, -1).astype(int); I = cv2.imread(IS, -1).astype(int)
tgt = (np.abs(R - I).max(-1) > 8) & (R[..., 3] >= 250)
# 每像素頂層件(manifest 件)
order = [n for n, att in spine_slots(sj) if att]; pid = {p['id']: p for p in parts}
top = np.full((H0, W0), '', object)
for n in order:
    if n in pid: top[canvas(Lo, pid[n])[..., 3] >= 128] = n
    else:
        im = cv2.imread(os.path.join(SD, f'setup_{n}.png'), -1)
        if im is not None: top[im[..., 3] >= 128] = n
rep = {}
for n in [o for o in order if o in set(top[tgt])]:  # 由後到前(後件先改,前件的 behind 合成才正確)
    if n not in pid: print('skip non-manifest top', n); continue
    m = tgt & (top == n); p = pid[n]; prev = order[order.index(n) - 1]
    cb = comp_stack(Lo, parts, upto=prev, spine_json=sj, setup_dir=SD)
    # r3b:目標色 = REF 真渲染 setup RGB(REF α≥250 → 不透明、非 PMA 讀回 = 直色);REF 時前件是 AA 半透明疊在後件上,
    #      只用 behind 合成會漏掉前件原本的半透明貢獻(belt 5px 殘差 → r3b 改)。behind 合成只用來確認後面不透底。
    ok = m & (cb[..., 3] >= 250); rgb = R[..., :3].astype(np.float32)
    x0, y0 = p['offset']; im = cv2.imread(os.path.join(Lo, p['file']), -1); ys, xs = np.nonzero(ok)
    im[ys - y0, xs - x0, :3] = rgb[ys, xs].astype(np.uint8); cv2.imwrite(os.path.join(Lo, p['file']), im)
    rep[n] = dict(px=int(ok.sum()), skipped_behind_alpha=int((m & ~ok).sum()), xy=[[int(x), int(y)] for y, x in zip(ys, xs)])
print(json.dumps({k: {kk: v for kk, v in r.items() if kk != 'xy'} for k, r in rep.items()}))
json.dump(rep, open(os.path.join(Lo, 'recolor_true.json'), 'w'), indent=1)
