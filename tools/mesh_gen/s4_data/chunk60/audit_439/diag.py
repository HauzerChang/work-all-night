"""chunk439 r2:tier-1 綠的注入案,注入塊覆蓋的 tile 在 base dump 中的狀態 + 注入後 tier-1/self Δθ。
python diag.py <base_dump.json> <inj_dump.json> <sel.png>"""
import json, sys, cv2, numpy as np
b, j, s = sys.argv[1:4]; T = 12
sel = cv2.imread(s, 0) > 0
B = {(q[0], q[1]): q for q in json.load(open(b))['parts']['tails_mass']['all_tiles']}
J = json.load(open(j))['parts']['tails_mass']; A = {(q[0], q[1]): q for q in J['all_tiles']}
SF = {(q[0], q[1]): q[2] for q in J.get('self', {}).get('flag_tiles', [])}
out = []
for (x, y), q in A.items():
    cov = sel[y:y + T, x:x + T].mean()
    if cov < 0.5: continue
    out.append(dict(xy=(x, y), cov=round(float(cov), 2), base=B.get((x, y), [None] * 7)[2], st=q[2], coh=q[3], d=q[5], thr=q[6], selfflag=SF.get((x, y))))
print(json.dumps(out))
