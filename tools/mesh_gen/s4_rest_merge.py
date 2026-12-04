"""S4 chunk352:把對 rest_* 臨時件(全畫布、offset 0)做的修補併回 rest_fg。
python tools/mesh_gen/s4_rest_merge.py <rest_fg_in.png> <part_before.png> <part_after.png> <rest_fg_out.png>
只寫 before≠after 的像素(RGBA 任一差 >0);印改動 px 數。"""
import sys, json, cv2, numpy as np
R, B, A, O = sys.argv[1:5]; r = cv2.imread(R, -1); b = cv2.imread(B, -1); a = cv2.imread(A, -1)
d = (b != a).any(2); r[d] = a[d]; cv2.imwrite(O, r); print(json.dumps({'changed_px': int(d.sum())}))
