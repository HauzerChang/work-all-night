"""S4 chunk352:前件正下方 rest 的 α 細縫補實。前件開孔(指縫轉透明)或擺動後,rest 在 SAM 切線留下的 α=0 細縫透成純黑。
python tools/mesh_gen/s4_rest_slit_fill.py --rest IN --out OUT --front-mask setup_<front>.png [--dilate 3 --k 9]
目標 = (前件 setup α≥128 外擴 dilate) ∩ (close_k(rest α) − rest α > 30);RGB 用 TELEA 由周圍 rest 不透明像素補,α=255。
setup 時這些像素在前件下方 → setup 合成不變。"""
import json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--rest', required=True); ap.add_argument('--out', required=True); ap.add_argument('--front-mask', required=True)
ap.add_argument('--dilate', type=int, default=3); ap.add_argument('--k', type=int, default=9); a = ap.parse_args()
R = cv2.imread(a.rest, -1); fm = (cv2.imread(a.front_mask, -1)[:, :, 3] >= 128).astype(np.uint8)
fm = cv2.dilate(fm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.dilate + 1,) * 2)) > 0
A = R[:, :, 3]; cl = cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k)))
t = fm & (cl.astype(int) - A.astype(int) > 30)
rgb = cv2.inpaint(np.ascontiguousarray(R[:, :, :3]), t.astype(np.uint8), 3, cv2.INPAINT_TELEA)
R[t, :3] = rgb[t]; R[t, 3] = 255; cv2.imwrite(a.out, R); print(json.dumps({'filled_px': int(t.sum())}))
