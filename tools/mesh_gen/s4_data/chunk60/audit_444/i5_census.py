"""chunk444 (i5):setup 可見的烤入髮絲(bake 遮罩 ∩ 上層合成 α<250)普查。
python audit_444/i5_census.py <layers> <mask.png> <Q/tag> <out.json>
每像素:上層透過率 T、主要遮蓋件(α 最大的上層 slot)、四動畫曝光幀數(該件該像素在第幾幀露出)。"""
import json,sys,os,cv2,numpy as np
from scipy import ndimage as nd
L,MK,QT,OUT=sys.argv[1:5]; H,W=898,460
mk=cv2.imread(MK,0)>0
S=f'{QT}/Idle'; od=[s['name'] for s in json.load(open(f'{S}/spine/jiuwei.json'))['slots']]
up=od[od.index('tails_mass')+1:]
T=np.ones((H,W)); A={}
for n in up:
  q=cv2.imread(f'{S}/fr/slots/setup_{n}.png',-1)
  if q is None: continue
  a=q[:,:,3]/255.0; T*=1-a; A[n]=a
cov=(1-T)*255
vis=mk&(cov<250)
ys,xs=np.nonzero(vis)
top=np.array([max(A,key=lambda n:A[n][y,x]) for y,x in zip(ys,xs)]) if len(ys) else np.array([])
from collections import Counter
amax=np.array([max(A[n][y,x] for n in A) for y,x in zip(ys,xs)])
# exposure: per anim, number of frames where tails pixel exposed (exp.npz count = frames exposed?)
expo={}
for an in ['Idle','Head_Tilt','Arm_Sway','Tail_Swish']:
  d=np.load(f'{QT}/{an}/fr/exp.npz'); expo[an]={'exposed_px':int((d['exposed']&vis).sum()),'count_mean':float(d['count'][vis].mean()) if len(ys) else 0,'count_max':int(d['count'][vis].max()) if len(ys) else 0}
lab,n=nd.label(vis,np.ones((3,3))); sz=np.bincount(lab.ravel())[1:]
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png')
r={'mask_px':int(mk.sum()),'setup_visible_px':int(vis.sum()),'cov_hist':np.histogram(cov[vis],[0,1,64,128,192,250])[0].tolist(),
 'top_cover':dict(Counter(top.tolist()).most_common()),'top_cover_amax_gt0':int((amax>0).sum()),'components':int(n),'comp_sizes_top':sorted(sz.tolist(),reverse=True)[:15],
 'bbox':[int(ys.min()),int(xs.min()),int(ys.max()),int(xs.max())] if len(ys) else None,'expo':expo}
np.save(OUT.replace('.json','_vis.npy'),vis)
json.dump(r,open(OUT,'w'),indent=1);print(json.dumps(r,indent=1))
