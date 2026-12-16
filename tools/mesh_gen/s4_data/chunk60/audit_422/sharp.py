"""糊度:目標區 σ1 帶能量 / σ2.5 帶能量,對本件 V 同比值。python sharp.py <layers> <mask.png> <maskdir>"""
import sys,json,cv2,numpy as np
sys.path.insert(0,'tools/mesh_gen'); import s4_orient_ghost as og
l,mp,md=sys.argv[1:4]; P=next(p for p in json.load(open(l+'/manifest.json'))['parts'] if p['id']=='tails_mass')
C=og.canvas(l,P); m=cv2.imread(mp,0)>0; mk=np.load(md+'/tails_mass.npz'); al=C[...,3]>=128
V=cv2.erode(al.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)&~mk['front']
f=C[...,:3].astype(np.float32)
def e(s,M): h=f-cv2.GaussianBlur(f,(0,0),s); return float(np.sqrt((h[M]**2).sum(1).mean()))
rt=e(1,m)/e(2.5,m); rv=e(1,V)/e(2.5,V)
print(json.dumps({'fine_ratio_tgt':round(rt,3),'fine_ratio_V':round(rv,3),'sharp_rel':round(rt/rv,2),'E25_tgt':round(e(2.5,m),2),'E25_V':round(e(2.5,V),2)}))
