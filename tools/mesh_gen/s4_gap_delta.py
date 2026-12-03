"""S4 chunk344:AC3b_ref —— 與參考 rig 逐幀比較合成圖「被包住的透明」(4-連通 α<128 不碰畫面邊)。
python tools/mesh_gen/s4_gap_delta.py <ref_fr> <new_fr> [--tol 30]
用途:補「原圖本來就有的洞」(orphan claim)會讓 setup 縫基準變小 → AC3b(frame − setup ≤150)假性 fail。
此閘改問:「新版每一幀有沒有比參考版多出任何被包住的透明像素?」pass:每幀 new ≤ tol。"""
import cv2, numpy as np, glob, os, sys, json, argparse
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new'); ap.add_argument('--tol', type=int, default=30)
ap.add_argument('--opaque-only', action='store_true', help='chunk345:只計「參考版不透明(α≥128)→新版被包住透明」;'
                '參考版已透明、僅因通道被封而變「被包住」的拓樸變化另列 topo_only,不計入判定')
a = ap.parse_args()
def enc(p):
    al = cv2.imread(p, -1)[:, :, 3]; lo = (al < 128).astype(np.uint8); n, lab = cv2.connectedComponents(lo, connectivity=4)
    b = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()); ok = np.array([k not in b for k in range(n)]); ok[0] = False; return ok[lab]
nw, rm, topo = [], [], []
for p in sorted(glob.glob(os.path.join(a.ref, 'f[0-9][0-9].png'))):
    A = enc(p); B = enc(os.path.join(a.new, os.path.basename(p))); N = B & ~A
    if a.opaque_only:
        op = cv2.imread(p, -1)[:, :, 3] >= 128; topo.append(int((N & ~op).sum())); N = N & op
    nw.append(int(N.sum())); rm.append(int((A & ~B).sum()))
out = dict(new=nw, removed=rm, new_max=max(nw), removed_mean=round(float(np.mean(rm)), 1), AC3b_ref=bool(max(nw) <= a.tol))
if a.opaque_only: out['topo_only'] = topo
print(json.dumps(out))
