#!/usr/bin/env python3
"""chunk425 (i2b):AC5r 旗標的「貼 Γ 細線」修補 —— H 側 t∈[0,--t1] 沿法線抄 t=--src-t 的同件較深 H 像素(只動 front∩α 內 = setup 不可見)。

python tools/mesh_gen/s4_seam_line_fix.py <layers_in> <layers_out> --part boot_right --mask-dir <bc> --tiles x,y[,x,y...] [--T 24]
"""
import argparse, json, os, shutil, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4_ridge_ghost as g  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('lin'); ap.add_argument('lout'); ap.add_argument('--part', required=True)
    ap.add_argument('--mask-dir', required=True); ap.add_argument('--tiles', required=True); ap.add_argument('--T', type=int, default=24)
    ap.add_argument('--t1', type=float, default=1.5); ap.add_argument('--src-t', type=float, default=3.0); ap.add_argument('--aerode', type=int, default=2)
    a = ap.parse_args()
    if os.path.abspath(a.lin) != os.path.abspath(a.lout):
        if os.path.exists(a.lout): shutil.rmtree(a.lout)
        shutil.copytree(a.lin, a.lout)
    man = json.load(open(os.path.join(a.lout, 'manifest.json'))); p = [q for q in man['parts'] if q['id'] == a.part][0]
    mk = dict(np.load(os.path.join(a.mask_dir, f'{a.part}.npz')))
    im = cv2.imread(os.path.join(a.lout, p['file']), -1); ox, oy = p['offset']; h, w = im.shape[:2]
    C = g.canvas(a.lout, p); al = C[..., 3] >= 128
    ale, nxg, nyg, ys, xs, nx, ny = g.gamma(mk, al, a.aerode)
    tl = [int(v) for v in a.tiles.split(',')]; tiles = {(tl[i + 1] // a.T, tl[i] // a.T) for i in range(0, len(tl), 2)}
    sel = np.array([((y // a.T), (x // a.T)) in tiles for y, x in zip(ys, xs)])
    okH = g.samp((ale & mk['front'] & mk['exposed']).astype(np.float32), xs[:, None] - nx[:, None] * np.arange(0, 7.0), ys[:, None] - ny[:, None] * np.arange(0, 7.0), cv2.INTER_NEAREST).mean(1) >= 0.7
    sel &= okH
    out = C.copy(); edit = np.zeros(al.shape, bool); n = 0
    for t in np.arange(0, a.t1 + 0.01, 0.5):
        X = xs[sel] - nx[sel] * t; Y = ys[sel] - ny[sel] * t
        xi = np.round(X).astype(int); yi = np.round(Y).astype(int)
        sx = X - nx[sel] * (a.src_t - t); sy = Y - ny[sel] * (a.src_t - t)
        col = np.stack([cv2.remap(C[..., c].astype(np.float32), sx[None].astype(np.float32), sy[None].astype(np.float32), cv2.INTER_LINEAR)[0] for c in range(3)], -1)
        okp = mk['front'][yi, xi] & al[yi, xi] & (C[yi, xi, 3] >= 250)
        out[yi[okp], xi[okp], :3] = np.clip(np.round(col[okp]), 0, 255).astype(np.uint8); edit[yi[okp], xi[okp]] = True
    im[..., :3] = out[oy:oy + h, ox:ox + w, :3]
    cv2.imwrite(os.path.join(a.lout, p['file']), im)
    print(json.dumps(dict(part=a.part, tiles=sorted(tiles), edited_px=int(edit.sum()), in_front=bool((edit & ~mk['front']).sum() == 0))))


if __name__ == '__main__':
    main()
