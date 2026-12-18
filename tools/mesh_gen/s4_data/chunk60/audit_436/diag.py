import sys, json, numpy as np, cv2
sys.path.insert(0,'tools/mesh_gen'); sys.argv=['x']
import s4_weird_fill as W
from s4_exposure_census import lab
L3='tools/mesh_gen/s4_data/chunk60/rig_v83/layers_final'
man=json.load(open(L3+'/manifest.json')); p=next(q for q in man['parts'] if q['id']=='tails_mass')
C=W.load_part(L3,p); al=C[:,:,3]>=128; Lb=lab(np.ascontiguousarray(C[:,:,:3]))
src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
z3=np.load('/tmp/q83/v83/expc/tails_mass.npz'); z4=np.load('/tmp/q83/v84/expc/tails_mass.npz')
f3,f4=z3['front'],z4['front']; print('front diff',(f3!=f4).sum(), 'cnt diff px',(z3['cnt']!=z4['cnt']).sum(), 'cnt sum diff', int(z3['cnt'].sum()-z4['cnt'].sum()))
H3=al&f3; H4=al&f4; V3=al&~H3; V4=al&~H4; rem=V3&~V4; print('removed V',rem.sum(), np.argwhere(rem)[:,::-1].tolist())
dc=np.linalg.norm(Lb-src,axis=2)
d3=W.dring(Lb,V3,H3); d4=W.dring(Lb,V4,H4)
ex4=(z4['cnt']*H4)>0
w3=H3&(d3>12)&(dc>=12); w4=H4&(d4>12)&(dc>=12)
new=w4&~w3; print('new weird',new.sum(),'new weird exposed',(new&ex4).sum())
ys,xs=np.nonzero(new&ex4); print('bbox',xs.min(),ys.min(),xs.max(),ys.max())
# for new weird pixels: nearest color in removed pixels
from scipy.spatial import cKDTree
rc=Lb[rem]; dd,ii=cKDTree(rc).query(Lb[ys,xs]); print('dist to removed-V colors med/max',np.median(dd),dd.max())
print('d3 med',np.median(d3[ys,xs]),'d4 med',np.median(d4[ys,xs]))
print('blob Lab mean',Lb[ys,xs].mean(0),'removed Lab',rc.mean(0), 'src at blob',src[ys,xs].mean(0))
# is it ring-radius effect: per tile V counts
np.savez('/tmp/q83/diag.npz',new=new&ex4,rem=rem)
