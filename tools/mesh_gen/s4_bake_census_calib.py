#!/usr/bin/env python3
"""chunk409:s4_bake_census foreign 偵測器正/負對照(需先跑 quick_ac5t v64 到 /tmp/q/v64 + census json 於 /tmp/q/census_v64.json)。
neg = 本件 setup 可見像素對半切,另一半當調色盤 → 誤報率;pos = 各遮擋件 setup 可見像素 → 召回。輸出 /tmp/q/foreign_calib.json。"""
import json,os,cv2,numpy as np
L='tools/mesh_gen/s4_data/chunk60/rig_v64/layers_final'; A='/tmp/q/v64/Idle'
m=json.load(open(L+'/manifest.json')); DO=[s['name'] for s in json.load(open(A+'/spine/jiuwei.json'))['slots']]
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png'); lab=cv2.cvtColor(src,cv2.COLOR_BGR2Lab).reshape(-1,3).astype(np.float32)
ld=lambda n: cv2.imread(f'{A}/fr/slots/setup_{n}.png',-1)
vis_of={}
for n in DO:
  im=ld(n)
  if im is None: continue
  a=im[:,:,3]>=250; fr=np.zeros_like(a)
  for q in DO[DO.index(n)+1:]:
    j=ld(q); 
    if j is not None: fr|=j[:,:,3]>=128
  vis_of[n]=a&~fr
res={}; rng=np.random.default_rng(1)
def nn(X,pal,ex=False):
  d=np.full(len(X),np.inf,np.float32)
  for i in range(0,len(X),2000):
    D=((X[i:i+2000,None]-pal[None])**2).sum(2)
    if ex: D[D==0]=np.inf
    d[i:i+2000]=np.sqrt(D.min(1))
  return d
cen=json.load(open('/tmp/q/census_v64.json'))['parts']
for pid,r in cen.items():
  if not r['occ']: continue
  p=next(p for p in m['parts'] if p['id']==pid); im=cv2.imread(L+'/'+p['file'],-1); x,y=p['offset']
  al=np.zeros((898,460),bool); al[y:y+im.shape[0],x:x+im.shape[1]]=im[:,:,3]>=128
  front=np.zeros_like(al)
  for q in DO[DO.index(pid)+1:]:
    j=ld(q)
    if j is not None: front|=j[:,:,3]>=250
  vi=np.flatnonzero((al&~front).ravel()); 
  if len(vi)<100: continue
  perm=rng.permutation(vi); pal=lab[perm[:min(4000,len(vi)//2)]]; held=lab[perm[len(vi)//2:][:3000]]
  thr=np.percentile(nn(pal,pal,True),99)
  neg=float((nn(held,pal)>thr).mean())
  pos={}
  for o in r['occ']:
    oi=np.flatnonzero(vis_of.get(o,np.zeros(1,bool)).ravel())
    if len(oi)<50: continue
    pos[o]=round(float((nn(lab[rng.choice(oi,min(2000,len(oi)),replace=False)],pal)>thr).mean()),3)
  res[pid]=dict(neg_fp=round(neg,3),pos_recall=pos); print(pid,res[pid])
json.dump(res,open('/tmp/q/foreign_calib.json','w'),indent=1)
