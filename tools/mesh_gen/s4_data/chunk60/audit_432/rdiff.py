# 渲染差(v79 vs 候選)逐動畫:變化 px/幀、ΔE>5 px/幀、平均 ΔE;python rdiff.py <frA_root> <frB_root>
import sys, glob, os, cv2, numpy as np
A, B = sys.argv[1:3]
for an in ['Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish']:
    fs = sorted(glob.glob(f'{A}/{an}/fr/f*.png')); ch = []; big = []; de = []
    for f in fs:
        a = cv2.imread(f, -1); b = cv2.imread(f.replace(A, B), -1)
        la = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2Lab).astype(float); lb = cv2.cvtColor(b[..., :3], cv2.COLOR_BGR2Lab).astype(float)
        d = np.linalg.norm(la - lb, axis=-1) * (a[..., 3] > 128); m = (np.abs(a.astype(int) - b).max(-1) > 2)
        ch.append(m.sum()); big.append((d > 12).sum()); de.append(d[m].mean() if m.any() else 0)
    print(an, 'frames', len(fs), 'chg/fr', round(np.mean(ch), 1), 'dE>5(lab255)/fr', round(np.mean(big), 1), 'mean_dE', round(float(np.mean(de)), 1))
