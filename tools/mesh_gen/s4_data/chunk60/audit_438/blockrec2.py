"""chunk438:塊召回 tier-1 / self / 聯集(相對 base json)。python blockrec2.py <base.json> <inj.json> <sel.png> <part>"""
import json, sys, cv2, numpy as np
b, j, s, p = sys.argv[1:5]; T = 12
def F(f, key):
    r = json.load(open(f))['parts'][p]
    return {(q[0], q[1]) for q in (r['flag_tiles'] if key == 't1' else r.get('self', {}).get('flag_tiles', []))}
sel = cv2.imread(s, 0) > 0; n, lab = cv2.connectedComponents(sel.astype(np.uint8)); out = {'blocks': n - 1}
new = {k: F(j, k) - F(b, k) for k in ('t1', 'self')}; new['union'] = new['t1'] | new['self']
for k, nw in new.items():
    hit = sum(1 for i in range(1, n) if any((lab[y:y + T, x:x + T] == i).any() for x, y in nw))
    out[k] = round(hit / max(1, n - 1), 2); out[k + '_out'] = sum(1 for x, y in nw if not sel[y:y + T, x:x + T].any())
print(json.dumps(out))
