"""S4 chunk342:AC9「隱藏內洞」閘 + 修正。
病因:部件貼圖內部的透明洞(切件/SAM 留下),setup 時被其他 slot(前或後)蓋住、合成看起來是實心;
大擺幅(Tail_Swish)時洞隨 mesh 移到空處 → 毛中出現黑洞(chunk342 r6 f21 袖旁)。AC3s 把自身閉運算內透明當天然縫扣掉,看不到。
AC9:每件 gap = close_k(alpha≥128) ∧ alpha<128,且 setup 時被「畫在它前面的 slot」覆蓋的像素數 ≤ --tol(預設 30)。
    setup 合成可見背景的縫 = 天然縫(毛束間),保留。
修正:對 gap∧covered 以 cv2.inpaint(mask = 全部 alpha<128 → 只用自身不透明像素外推;AC7 教訓)填 RGB、alpha=255。
python tools/mesh_gen/s4_hidden_gap_fill.py --src <layers> --render <PER_SLOT 渲染 fr 目錄> [--parts tails_mass] [--k 15] [--out <layers_out>]
"""
import json, cv2, numpy as np, os, shutil, argparse, glob
ap = argparse.ArgumentParser(); ap.add_argument('--src', required=True); ap.add_argument('--render', required=True)
ap.add_argument('--parts', default=None); ap.add_argument('--k', type=int, default=15); ap.add_argument('--tol', type=int, default=30); ap.add_argument('--out')
ap.add_argument('--spine', required=True, help='jiuwei.json:取 draw order,只算「畫在前面」的 slot 覆蓋(後方覆蓋的洞補了會改 setup 外觀 → AC1)')
a = ap.parse_args(); S = a.src.rstrip('/') + '/'; R = a.render.rstrip('/') + '/slots/'
m = json.load(open(S + 'manifest.json')); H, W = 898, 460
setup = {q.split('setup_', 1)[1][:-4]: cv2.imread(q, -1)[:, :, 3] >= 128 for q in glob.glob(R + 'setup_*.png')}
order = [q['name'] for q in json.load(open(a.spine))['slots']]
want = set(a.parts.split(',')) if a.parts else None; rep = {}; fixes = {}
for p in m['parts']:
    if want and p['id'] not in want: continue
    im = cv2.imread(S + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    al = (im[:, :, 3] >= 128).astype(np.uint8)
    pad = a.k; alp = cv2.copyMakeBorder(al, pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
    gap = (cv2.morphologyEx(alp, cv2.MORPH_CLOSE, np.ones((a.k, a.k), np.uint8))[pad:-pad, pad:-pad] > 0) & (al == 0)
    cov = np.zeros((H, W), bool)
    for nm, sa in setup.items():
        if nm in order and p['id'] in order and order.index(nm) > order.index(p['id']): cov |= sa
    covl = np.zeros((h, w), bool); y1, x1 = min(H, y + h), min(W, x + w); covl[:y1 - y, :x1 - x] = cov[y:y1, x:x1]
    hid = gap & covl; rep[p['id']] = int(hid.sum())
    if hid.any(): fixes[p['id']] = (p, im, hid)
tot = sum(rep.values()); out = {'AC9_hidden_gap': tot <= a.tol, 'total': tot, 'per_part': {k: v for k, v in rep.items() if v}}
if a.out:
    O = a.out.rstrip('/') + '/'
    if os.path.abspath(S) != os.path.abspath(O):
        os.makedirs(O, exist_ok=True)
        for f in os.listdir(S):
            if os.path.isfile(S + f): shutil.copy(S + f, O + f)
    for pid, (p, im, hid) in fixes.items():
        msk = ((im[:, :, 3] < 128) | hid).astype(np.uint8) * 255
        rgb = cv2.inpaint(np.ascontiguousarray(im[:, :, :3]), msk, 5, cv2.INPAINT_TELEA)
        o = im.copy(); o[hid, :3] = rgb[hid]; o[hid, 3] = 255
        cv2.imwrite(O + p['file'], o); p['notes'] = p.get('notes', '') + f' [s4_hidden_gap_fill: {int(hid.sum())}px 隱藏內洞補實]'
    json.dump(m, open(O + 'manifest.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(out, open(O + 'hidden_gap_report.json', 'w'), indent=1)
print(json.dumps(out, ensure_ascii=False))
