"""每個注入塊內 tile 的判定狀態統計(--dump json)。python missdiag.py <inj.json> <sel.png> <part>"""
import json, sys, cv2, numpy as np, collections
j, s, p = sys.argv[1:4]; T = 12; d = json.load(open(j))['parts'][p]['all_tiles']
sel = cv2.imread(s, 0) > 0; n, lab = cv2.connectedComponents(sel.astype(np.uint8)); tot = collections.Counter(); rows = []
for i in range(1, n):
    m = lab == i; c = collections.Counter(); dth = []
    for x, y, why, coh, R, dt, th in d:
        if m[y:y + T, x:x + T].sum() >= 36:
            w = 'flag' if (why == 'ok' and dt is not None and th is not None and dt > th) else why; c[w] += 1
            if why == 'ok': dth.append((dt, th))
    tot.update(c); rows.append((i, dict(c), dth))
for r in rows: print(r)
print('TOTAL', dict(tot))
