"""chunk439 r3:每塊召回 t1 / self / oh(直方圖)/ 舊聯集 / 新聯集;out = 塊外新旗標。
python blockrec3.py <og_base> <og_inj> <oh_base> <oh_inj> <sel.png>"""
import json, sys, cv2, numpy as np
ob, oi, hb, hi, s = sys.argv[1:6]; T = 12; p = 'tails_mass'
def og(f, k):
    r = json.load(open(f))['parts'][p]; L = r['flag_tiles'] if k == 't1' else r.get('self', {}).get('flag_tiles', [])
    return {(q[0], q[1]) for q in L}
def oh(f): return {(q[0], q[1]) for q in json.load(open(f))['flag_tiles']}
sel = cv2.imread(s, 0) > 0; n, lab = cv2.connectedComponents(sel.astype(np.uint8))
new = {'t1': og(oi, 't1') - og(ob, 't1'), 'self': og(oi, 'self') - og(ob, 'self'), 'oh': oh(hi) - oh(hb)}
new['old'] = new['t1'] | new['self']; new['new'] = new['old'] | new['oh']
out = {'blocks': n - 1}
for k, nw in new.items():
    hit = [i for i in range(1, n) if any((lab[y:y + T, x:x + T] == i).any() for x, y in nw)]
    out[k] = len(hit); out[k + '_out'] = sum(1 for x, y in nw if not sel[y:y + T, x:x + T].any())
print(json.dumps(out))
