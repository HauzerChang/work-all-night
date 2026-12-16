"""og.json 旗標 tile ∩ front ∩ exposed → 目標 mask。python mkmask.py og.json bc_dir out.png"""
import json, sys, cv2, numpy as np
d = json.load(open(sys.argv[1]))['parts']['tails_mass']; z = np.load(sys.argv[2] + '/tails_mass.npz')
m = np.zeros((898, 460), bool)
for t in d["flag_tiles"]:
    x, y = t[0], t[1]
    m[y:y + 12, x:x + 12] = True
m &= z['front'] & z['exposed']; cv2.imwrite(sys.argv[3], m.astype(np.uint8) * 255); print(int(m.sum()))
