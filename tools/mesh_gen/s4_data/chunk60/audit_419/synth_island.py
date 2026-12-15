"""chunk419 (f2b) 合成「孤島塞子移除」:每幀清 slot S 的所有非最大 α≥128 連通塊中與 G=close9(他件)∧他件<128 有交集者(≤cap px,含 α>0 AA 環 dilate1)。
python synth_island.py <src_fr> <out_fr> --slot S [--cap 400] [--dry]"""
import argparse, glob, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--slot', required=True)
ap.add_argument('--cap', type=int, default=400); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
if not a.dry: shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.src, a.out)
D = a.src if a.dry else a.out; K9 = np.ones((9, 9), np.uint8); per = []
for p in sorted(glob.glob(f'{D}/f[0-9][0-9].png') + glob.glob(f'{D}/f[0-9][0-9][0-9].png')):
    fi = os.path.basename(p)[:-4]; me = f'{D}/slots/{fi}_{a.slot}.png'
    if not os.path.exists(me): per.append(0); continue
    S = cv2.imread(me, -1); oth = np.zeros(S.shape[:2], np.uint8)
    for q in glob.glob(f'{D}/slots/{fi}_*.png'):
        if q != me: oth = np.maximum(oth, cv2.imread(q, -1)[..., 3])
    ob = (oth >= 128).astype(np.uint8); G = (cv2.morphologyEx(ob, cv2.MORPH_CLOSE, K9) > 0) & (ob == 0); G[880:] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((S[..., 3] >= 128).astype(np.uint8))
    if n < 3: per.append(0); continue
    big = 1 + int(np.argmax(st[1:, 4])); m = np.zeros(G.shape, bool)
    for k in range(1, n):
        if k != big and st[k, 4] <= a.cap and (G & (lab == k)).any(): m |= lab == k
    m = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (S[..., 3] > 0); per.append(int(m.sum()))
    if a.dry or not m.any(): continue
    c = cv2.imread(p, -1); keep = 1 - S[..., 3] / 255.
    # 合成 α 精確重組:a = 1-Π(1-a_i),移除 S 後 a' = 1-(1-a)/(1-a_S)
    ac = c[..., 3] / 255.; aS = S[..., 3] / 255.; new = 1 - (1 - ac) / np.maximum(1 - aS, 1e-3)
    c[m, 3] = np.clip(new[m] * 255 + .5, 0, 255).astype(np.uint8); cv2.imwrite(p, c); S[m, 3] = 0; cv2.imwrite(me, S)
print('island px', sum(per), 'per', per)
