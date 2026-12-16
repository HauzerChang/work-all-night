"""旗標 tile 落在 sel(合成區)內的數量 / 外的數量。python evalsel.py og.json sel.png"""
import json, sys, cv2
d = json.load(open(sys.argv[1]))['parts']['tails_mass']; sel = cv2.imread(sys.argv[2], 0) > 0
fi = [t for t in d['flag_tiles'] if sel[t[1] + 6, t[0] + 6]]
nt = sum(1 for y in range(0, 898, 12) for x in range(0, 460, 12) if sel[y + 6 if y + 6 < 898 else y, x + 6 if x + 6 < 460 else x])
print(json.dumps({'in': len(fi), 'sel_tiles': nt, 'out': d['flag'] - len(fi), 'flag': d['flag'], 'baked': d['flag_baked']}))
