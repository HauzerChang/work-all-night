# chunk437 r2:v84 tails AC5w 怪塊像素畫像 —— ring/全域/色度/sheer/原圖
# python audit_437/probe.py <layers> <work> <expc> [slot]
import sys,json,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as W
from s4_exposure_census import lab, sheer_cover
from scipy.spatial import cKDTree
L,WK,EC=sys.argv[1:4]; sid=sys.argv[4] if len(sys.argv)>4 else 'tails_mass'
man=json.load(open(L+'/manifest.json')); p=[q for q in man['parts'] if q['id']==sid][0]
src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png')); C=W.load_part(L,p); al=C[:,:,3]>=128
z=np.load(f'{EC}/{sid}.npz'); H=al&z['front']; V=al&~H; ex=(z['cnt']*H)>0
Lb=lab(np.ascontiguousarray(C[:,:,:3])); d=W.dring(Lb,V,H); dc=np.linalg.norm(Lb-src,axis=2)
thr=12.0; we=ex&(d>thr)&(dc>=12)
m=cv2.morphologyEx(we.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
n,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); bi=st[1:,4].argmax()+1; B=lb==bi
sh=sheer_cover(WK,'Idle',sid,['sleeve_left'])
# small enclosed V comps
nv,lv,sv,_=cv2.connectedComponentsWithStats(V.astype(np.uint8),connectivity=8)
small=[i for i in range(1,nv) if sv[i,4]<=64]
print('blob',int(B.sum()),st[bi,:4].tolist(),'sheer frac',float(sh[B].mean()),'smallV comps',len(small),'px',int(sum(sv[i,4] for i in small)))
by,bx=np.nonzero(B); P=Lb[by,bx]
print('blob Lab med',np.median(P,0).round(1),'src med',np.median(src[by,bx],0).round(1))
vy,vx=np.nonzero(V); gv=cKDTree(Lb[vy,vx]); dg,_=gv.query(P); print('global V nearest med',np.median(dg).round(1))
gab=cKDTree(Lb[vy,vx][:,1:]); dab,_=gab.query(P[:,1:]); print('global ab nearest med',np.median(dab).round(1))
print('V L p1/p50/p99',np.percentile(Lb[V][:,0],[1,50,99]).round(1))
# ring V without small comps
Vns=V.copy()
for i in small: Vns[lv==i]=False
d2=W.dring(Lb,Vns,H); print('dring blob med  V',np.median(d[B]).round(1),' V-no-small',np.median(d2[B]).round(1))
# how many V px within 160px of blob center & sheer-covered-neighbour V
cy,cx=by.mean(),bx.mean(); tv=cKDTree(np.column_stack([vx,vy])); idx=tv.query_ball_point([cx,cy],160)
rv=Lb[vy[idx],vx[idx]]; print('ring160 V n',len(idx),'L p50/p99',np.percentile(rv[:,0],[50,99]).round(1))
# H under sheer: src colours there (original = sheer-tinted tails)
shH=H&sh; print('sheer H px',int(shH.sum()),'src L p50/p99 under sheer',np.percentile(src[shH][:,0],[50,99]).round(1) if shH.any() else None)
ds,_=cKDTree(src[shH]).query(P) if shH.any() else (None,None); print('blob → nearest src-under-sheer colour med',np.median(ds).round(1) if ds is not None else None)
