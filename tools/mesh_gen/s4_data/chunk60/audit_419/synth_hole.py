"""chunk419 (f2b) 像素級合成對照:複製 PER_SLOT fr,每幀在 slot S 的「單獨覆蓋」區(其他 slot α=0、S α≥250)
距離變換最大處挖 B×B 塊(S 與合成 α→0)= 受控的「移除碎屑」→ 讓 AC3p/AC3d raw 回歸,檢驗 --fp-src 歸因。
--extra T:B2  另在 slot T 單獨覆蓋區挖 B2 塊(不宣告 → 應 a_out>0 失效)
python synth_hole.py <src_fr> <out_fr> --slot S --b 7 [--extra T:5]"""
import argparse, glob, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--slot', required=True)
ap.add_argument('--b', type=int, default=7); ap.add_argument('--extra', default=''); a = ap.parse_args()
shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.src, a.out)
def dig(fi, S, B):
    sl = sorted(glob.glob(f'{a.out}/slots/{fi}_*.png')); al = {q: cv2.imread(q, -1) for q in sl}
    me = f'{a.out}/slots/{fi}_{S}.png'
    if me not in al: return 0
    oth = np.zeros(al[me].shape[:2], np.uint8)
    for q, im in al.items():
        if q != me: oth = np.maximum(oth, im[..., 3])
    sole = ((al[me][..., 3] >= 250) & (oth == 0)).astype(np.uint8); sole[880:] = 0
    dt = cv2.distanceTransform(sole, cv2.DIST_L2, 3)
    if dt.max() < B / 2 + 2: return 0
    y, x = np.unravel_index(dt.argmax(), dt.shape); h = B // 2
    al[me][y - h:y - h + B, x - h:x - h + B, 3] = 0; cv2.imwrite(me, al[me])
    c = cv2.imread(f'{a.out}/{fi}.png', -1); c[y - h:y - h + B, x - h:x - h + B, 3] = 0; cv2.imwrite(f'{a.out}/{fi}.png', c)
    return B * B
n = 0; skipped = []
for p in sorted(glob.glob(f'{a.out}/f[0-9][0-9].png') + glob.glob(f'{a.out}/f[0-9][0-9][0-9].png')):
    fi = os.path.basename(p)[:-4]; k = dig(fi, a.slot, a.b); n += k
    if not k: skipped.append(fi)
    if a.extra:
        T, B2 = a.extra.split(':'); dig(fi, T, int(B2))
print('dug px', n, 'skipped', skipped)
