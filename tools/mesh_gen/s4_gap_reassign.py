#!/usr/bin/env python3
"""chunk389 (p):AC12v 修法 —— 把「像 C」的夾縫帶從下層件 P 改歸上層件 C(像素原樣、α 255),P 原處變 H 再補料。
setup:C 在 P 之上且帶原本是 P 的 setup 可見 → C 同像素蓋上,合成逐位元同(只搬 P α==255 的像素)。
P 補料:TELEA(帶寬 ≤12px,兩側皆本件)+ 選配 HF 注入(同件 V 鄰域 HF std × hf,避免 AC5p 平塊)。
python tools/mesh_gen/s4_gap_reassign.py <layers_in> <spine.json> <layers_out> [--min-area 30] [--pairs C|P,...] [--hf 1.0] [--r 4] [--seed 0] [--mask-out m.npz]
"""
import argparse, json, os, shutil, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_gap_band as gb  # noqa: E402
from s4_exposure_census import W0, H0  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('spine'); ap.add_argument('out')
    ap.add_argument('--min-area', type=int, default=30); ap.add_argument('--pairs', default=''); ap.add_argument('--hf', type=float, default=1.0)
    ap.add_argument('--r', type=int, default=4); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--grow', type=int, default=0); ap.add_argument('--mask-out', help='npz:每個 P 的搬移遮罩(全畫布 bool)')
    a = ap.parse_args()
    if os.path.abspath(a.out) != os.path.abspath(a.layers):
        shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); parts = {p['id']: p for p in man['parts']}
    P = gb.load(a.layers); order = [s['name'] for s in json.load(open(a.spine))['slots']]
    B = [b for b in gb.analyse(P, order) if b['like_C'] and b['area'] >= a.min_area]
    if a.pairs: B = [b for b in B if f"{b['C']}|{b['P']}" in a.pairs.split(',')]
    rng = np.random.default_rng(a.seed); log = []; touched = set(); moved = {}
    for b in B:
        c, p, m = b['C'], b['P'], b['_m']
        if a.grow: m = (cv2.dilate(m.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0) & (P[p][..., 3] >= 250) & ~(P[c][..., 3] >= 128) & (cv2.morphologyEx((P[c][..., 3] >= 128).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0)
        mv = m & (P[p][..., 3] == 255)  # α254 也不搬:C α255 蓋上會讓 setup 合成 α 254→255
        P[c][mv] = P[p][mv]; P[c][mv, 3] = 255
        # P 補料:TELEA + HF
        rgb = np.ascontiguousarray(P[p][..., :3]); f = cv2.inpaint(rgb, mv.astype(np.uint8) * 255, a.r, cv2.INPAINT_TELEA)
        if a.hf > 0:
            ring = (cv2.dilate(mv.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0) & ~mv & (P[p][..., 3] >= 250)
            lp = cv2.GaussianBlur(rgb.astype(np.float32), (0, 0), 1.5); hf = rgb.astype(np.float32) - lp
            sd = hf[ring].std(0) if ring.sum() > 20 else np.zeros(3)
            # 搬鄰近 V 的 HF(隨機位移 8–16px 取樣,保留筆觸統計)而非白噪
            ys, xs = np.nonzero(mv); src_y, src_x = np.nonzero(ring)
            pick = rng.integers(len(src_y), size=len(ys)) if len(src_y) else None
            if pick is not None:
                ff = f.astype(np.float32); ff[ys, xs] += a.hf * hf[src_y[pick], src_x[pick]]
                f = np.clip(ff, 0, 255).astype(np.uint8)
        P[p][mv, :3] = f[mv]
        moved[p] = moved.get(p, np.zeros((H0, W0), bool)) | mv
        touched |= {c, p}; log.append({'C': c, 'P': p, 'moved': int(mv.sum()), 'bbox': b['bbox'], 'voteC': b['voteC']})
    for s in touched:
        q = parts[s]; x, y = q['offset']; w, h = q['size']
        A = P[s][..., 3] > 0; ys, xs = np.nonzero(A)
        nx0, ny0, nx1, ny1 = min(x, xs.min()), min(y, ys.min()), max(x + w, xs.max() + 1), max(y + h, ys.max() + 1)
        if (nx0, ny0, nx1, ny1) != (x, y, x + w, y + h):
            q['offset'] = [int(nx0), int(ny0)]; q['size'] = [int(nx1 - nx0), int(ny1 - ny0)]; x, y, w, h = nx0, ny0, nx1 - nx0, ny1 - ny0
        cv2.imwrite(os.path.join(a.out, q['file']), P[s][y:y + h, x:x + w])
    man.setdefault('notes_chunk389', 'AC12v gap-band reassign: ' + json.dumps(log, ensure_ascii=False))
    json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    if a.mask_out: np.savez_compressed(a.mask_out, **moved)
    print(json.dumps(log, ensure_ascii=False))


if __name__ == '__main__':
    main()
