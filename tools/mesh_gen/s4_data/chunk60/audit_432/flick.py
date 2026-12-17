# 變化區時間閃爍:M = v79/候選 任一幀差>2 的聯集;比較兩版在 M 內相鄰幀 |ΔLab| 平均(低 = 較穩)
import sys, glob, cv2, numpy as np
A, B = sys.argv[1:3]
for an in ['Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish']:
    fs = sorted(glob.glob(f'{A}/{an}/fr/f*.png'))
    la = [cv2.imread(f, -1) for f in fs]; lb = [cv2.imread(f.replace(A, B), -1) for f in fs]
    M = np.zeros(la[0].shape[:2], bool)
    for a, b in zip(la, lb): M |= np.abs(a.astype(int) - b).max(-1) > 2
    M = cv2.dilate(M.astype(np.uint8), np.ones((3, 3))) > 0
    lab = lambda im: cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2Lab).astype(float)
    fl = lambda L: np.mean([np.linalg.norm(lab(L[i]) - lab(L[i - 1]), axis=-1)[M].mean() for i in range(1, len(L))])
    print(an, 'M px', int(M.sum()), 'flicker v79', round(fl(la), 2), 'cand', round(fl(lb), 2))
