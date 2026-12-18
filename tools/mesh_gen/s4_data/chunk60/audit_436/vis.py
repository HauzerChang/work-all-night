import sys,json,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as W
L3='tools/mesh_gen/s4_data/chunk60/rig_v83/layers_final'
man=json.load(open(L3+'/manifest.json')); p=next(q for q in man['parts'] if q['id']=='tails_mass')
C=W.load_part(L3,p); z=np.load('/tmp/q83/diag.npz'); new=z['new']; rem=z['rem']
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png')
z4=np.load('/tmp/q83/v84/expc/tails_mass.npz'); H=(C[:,:,3]>=128)&z4['front']
x0,y0,x1,y1=60,260,260,470
t=C[:,:,:3].copy(); t[C[:,:,3]<128]=(255,0,255)
o=t.copy(); o[H]=(o[H]*0.6).astype(np.uint8); o[new]=(0,255,255); o[rem]=(0,0,255)
# Arm_Sway frame with max exposure of new pixels: pick frame setup + a mid frame
import glob
fr=sorted(glob.glob('/tmp/q83/v84/Arm_Sway/fr/f*.png'))
fr=[f for f in fr if '/slots/' not in f]
im=cv2.imread(fr[len(fr)//2])[:,:,:3] if fr else src
crop=lambda a: cv2.resize(a[y0:y1,x0:x1],None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST)
cv2.imwrite('/tmp/q83/vis_blob.png',np.hstack([crop(src),crop(t),crop(o),crop(im)]))
print(fr[len(fr)//2] if fr else None)
