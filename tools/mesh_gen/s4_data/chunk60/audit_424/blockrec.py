"""block recall:注入塊(inject_sel.png 連通塊)內有 ≥1 新旗標 tile(相對 base json)= 召回。python blockrec.py <base.json> <inj.json> <sel.png> <part>"""
import json, sys, cv2, numpy as np
b, j, s, p = sys.argv[1:5]; T = 12
f0 = {(r[0], r[1]) for r in json.load(open(b))['parts'][p]['flag_tiles']}; f1 = {(r[0], r[1]) for r in json.load(open(j))['parts'][p]['flag_tiles']}
new = f1 - f0; gone = f0 - f1; sel = cv2.imread(s, 0) > 0; n, lab = cv2.connectedComponents(sel.astype(np.uint8))
hit = 0
for i in range(1, n):
    m = lab == i
    if any(m[y:y + T, x:x + T].any() for x, y in new): hit += 1
out_new = sum(1 for x, y in new if not sel[y:y + T, x:x + T].any())
print(json.dumps({'blocks': n - 1, 'hit': hit, 'recall': round(hit / max(1, n - 1), 2), 'new_flags': len(new), 'new_outside': out_new, 'gone': len(gone)}))
