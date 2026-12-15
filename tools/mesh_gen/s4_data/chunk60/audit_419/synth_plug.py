"""chunk419 (f2b) 合成「塞子移除」:每幀找 G = close9(他件 α≥128) ∧ 他件<128 ∧ S α≥128(S 塞在他件縫中的像素),
取最大連通塊(≤ --cap px)把 S 與合成 α→0 —— 模擬「移除卡在縫裡的碎屑」,這才是 AC3p 看得到的型態(單件內洞 = S 天然縫被扣)。
python synth_plug.py <src_fr> <out_fr> --slot S [--cap 200] [--extra T:5]"""
import argparse, glob, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--slot', required=True)
ap.add_argument('--cap', type=int, default=200); ap.add_argument('--extra', default=''); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
if not a.dry: shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.src, a.out)
D = a.src if a.dry else a.out; K9 = np.ones((9, 9), np.uint8); tot = 0; per = []
for p in sorted(glob.glob(f'{D}/f[0-9][0-9].png') + glob.glob(f'{D}/f[0-9][0-9][0-9].png')):
    fi = os.path.basename(p)[:-4]; me = f'{D}/slots/{fi}_{a.slot}.png'
    if not os.path.exists(me): per.append(0); continue
    S = cv2.imread(me, -1); oth = np.zeros(S.shape[:2], np.uint8)
    for q in glob.glob(f'{D}/slots/{fi}_*.png'):
        if q != me: oth = np.maximum(oth, cv2.imread(q, -1)[..., 3])
    ob = (oth >= 128).astype(np.uint8); G = (cv2.morphologyEx(ob, cv2.MORPH_CLOSE, K9) > 0) & (ob == 0) & (S[..., 3] >= 128); G[880:] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(G.astype(np.uint8))
    ks = [k for k in range(1, n) if st[k, 4] <= a.cap]
    if not ks: per.append(0); continue
    k = max(ks, key=lambda k: st[k, 4]); m = lab == k; per.append(int(m.sum())); tot += int(m.sum())
    if a.dry: continue
    S[m, 3] = 0; cv2.imwrite(me, S); c = cv2.imread(p, -1); c[m, 3] = 0; cv2.imwrite(p, c)
    if a.extra:
        T, B = a.extra.split(':'); B = int(B); tp = f'{D}/slots/{fi}_{T}.png'; t = cv2.imread(tp, -1)
        o2 = ((t[..., 3] >= 250) & (np.maximum(oth, S[..., 3]) * 0 == 0)).astype(np.uint8); o2[880:] = 0
        dt = cv2.distanceTransform(o2, cv2.DIST_L2, 3); y, x = np.unravel_index(dt.argmax(), dt.shape); h = B // 2
        t[y-h:y-h+B, x-h:x-h+B, 3] = 0; cv2.imwrite(tp, t); c = cv2.imread(p, -1); c[y-h:y-h+B, x-h:x-h+B, 3] = 0; cv2.imwrite(p, c)
print('plug px', tot, 'per', per)
