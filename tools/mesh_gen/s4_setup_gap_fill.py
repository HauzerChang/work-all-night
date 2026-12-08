"""S4 chunk377:setup 件間透明縫補實(AC1g)。setup 渲染在 tails|sash/boot、leg|skirt 等交界留 1–3px α<128 縫(暗底 bg 看不出,
AC1 iou/L1 抓不到;任何亮背景都是一條條透底線)。把縫像素歸給相鄰件之一並 α=255。
python tools/mesh_gen/s4_setup_gap_fill.py <layers_in> <layers_out> --setup <fr/setup.png> --order a,b,c [--assign upper|lower] [--color own|src] [--dil 4]
       [--only S1,S2](只准延伸這些件) [--skip S](不准延伸) [--mask-out M.png] [--dry]
gap = close_k(setup α≥128,橢圓 k=5)∩ setup α<128,y<888(ref_fg 限制會漏:ref 是切件聯集,自帶同樣的縫;--use-ref 保留舊定義)。
候選件 = manifest α≥128 距離 ≤dil 的切件(底墊/rest_* 不延伸);assign=upper 取 draw order 最上者、lower 取最下者。
color=own:TELEA 以該件自身不透明像素;src:原圖色。必要時擴大件 bbox(改 manifest offset)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--setup', required=True); ap.add_argument('--order', required=True)
ap.add_argument('--assign', default='upper', choices=['upper', 'lower']); ap.add_argument('--color', default='own', choices=['own', 'src'])
ap.add_argument('--dil', type=float, default=4); ap.add_argument('--only'); ap.add_argument('--skip', default=''); ap.add_argument('--mask-out'); ap.add_argument('--dry', action='store_true')
ap.add_argument('--k', type=int, default=5, help='close 核(縫寬 ≤k-1);ref 模式用 9');ap.add_argument('--min-parts', type=int, default=2, help='縫像素 dil 內至少幾個不同切件(2 = 件間縫;1 會含單件外輪廓髮絲間隙)');ap.add_argument('--geo', action='store_true', help='候選改為「從該件不透明像素沿 gap 8 連通測地成長 ≤dil 步可達」(避免隔空延伸成孤島 → AC12g)');ap.add_argument('--use-ref', action='store_true', help='舊定義:限 ref_fg(會漏 — ref 由切件聯集組成,本身帶縫)')
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--rest-fg', default='tools/mesh_gen/s4_data/chunk60/rig_v1/rest_fg.png')
a = ap.parse_args(); H, W = 898, 460
def gapmask(setup_path):
    su = cv2.imread(setup_path, -1); fa = (su[:, :, 3] >= 128).astype(np.uint8)
    ref = cv2.imread(a.rest_fg, -1)[:, :, 3] >= 128
    Dd = 'tools/mesh_gen/s4_data/chunk60/cut_sam_v5_filled/'; mm = json.load(open(Dd + 'manifest.json'))
    for p in mm['parts']:
        im = cv2.imread(Dd + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]; ref[y:y + h, x:x + w] |= im[:, :, 3] >= 128
    g = (cv2.morphologyEx(fa, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k))) > 0) & (fa == 0)
    if a.use_ref: g &= ref
    g[888:] = False; return g
if __name__ == '__main__':
    g = gapmask(a.setup)
    m = json.load(open(os.path.join(a.layers, 'manifest.json'))); order = a.order.split(',')
    only = set(a.only.split(',')) if a.only else None; skip = set(filter(None, a.skip.split(',')))
    full = {}
    for p in m['parts']:
        if p['id'] not in order or '_under' in p['id'] or p['id'].endswith('_back') or p['id'] in skip or (only and p['id'] not in only): continue
        im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; c = np.zeros((H, W, 4), np.uint8)
        hh, ww = min(im.shape[0], H - y), min(im.shape[1], W - x); c[y:y + hh, x:x + ww] = im[:hh, :ww]; full[p['id']] = (p, c)
    ids = sorted(full, key=order.index)  # 由下而上
    if a.geo:
        k3 = np.ones((3, 3), np.uint8); oks = []
        for i in ids:
            r = full[i][1][:, :, 3] >= 128
            for _ in range(int(a.dil)): r = r | ((cv2.dilate(r.astype(np.uint8), k3) > 0) & g)
            oks.append(r & g)
        ok = np.stack(oks)
    else:
        D = np.stack([cv2.distanceTransform((full[i][1][:, :, 3] < 128).astype(np.uint8), cv2.DIST_L2, 3) for i in ids])
        ok = D <= a.dil
    anyok = (ok.sum(0) >= a.min_parts) & g
    idx = np.arange(len(ids))[:, None, None]
    pick = np.where(ok, idx, -1).max(0) if a.assign == 'upper' else np.where(ok, idx, 10 ** 6).min(0)
    src = cv2.imread(a.src)
    stat = {}
    if not a.dry and os.path.abspath(a.out) != os.path.abspath(a.layers): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
    for k, s in enumerate(ids):
        sel = anyok & (pick == k)
        if not sel.any(): continue
        stat[s] = int(sel.sum())
        if a.dry: continue
        p, c = full[s]
        if a.color == 'src': c[sel, :3] = src[sel]
        else:
            known = c[:, :, 3] >= 128; fillm = (~known).astype(np.uint8)
            inp = cv2.inpaint(np.ascontiguousarray(c[:, :, :3]), fillm, 3, cv2.INPAINT_TELEA); c[sel, :3] = inp[sel]
        c[sel, 3] = 255
        ys, xs = np.nonzero(c[:, :, 3]); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        ox, oy = p['offset']; im = cv2.imread(os.path.join(a.layers, p['file']), -1)
        x0, y0 = min(x0, ox), min(y0, oy); x1, y1 = max(x1, ox + im.shape[1]), max(y1, oy + im.shape[0])
        cv2.imwrite(os.path.join(a.out, p['file']), c[y0:y1, x0:x1])
        P = next(q for q in m['parts'] if q['id'] == s); P['offset'] = [int(x0), int(y0)]
    if not a.dry: json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
    if a.mask_out: cv2.imwrite(a.mask_out, (anyok * 255).astype(np.uint8))
    print(json.dumps({'gap_px': int(g.sum()), 'assignable': int(anyok.sum()), 'per_part': stat}))
