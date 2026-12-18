import sys,json,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as W
from scipy.spatial import cKDTree
L3='tools/mesh_gen/s4_data/chunk60/rig_v83/layers_final'
man=json.load(open(L3+'/manifest.json')); p=next(q for q in man['parts'] if q['id']=='tails_mass')
C=W.load_part(L3,p); al=C[:,:,3]>=128
z=np.load('/tmp/q83/diag.npz'); new=z['new']
for tag in ('v83','v84'):
    f=np.load(f'/tmp/q83/{tag}/expc/tails_mass.npz')['front']; H=al&f; V=al&~H
    dist=cv2.distanceTransform((~V).astype(np.uint8),cv2.DIST_L2,5); vy,vx=np.nonzero(V); tv=cKDTree(np.column_stack([vx,vy]))
    qy,qx=np.nonzero(H); T=24; tid=(qy//T)*10000+qx//T; ny,nx=np.nonzero(new); nt=set(((ny//T)*10000+nx//T).tolist())
    allc=[]; 
    for t in np.unique(tid):
        s=tid==t; ys,xs=qy[s],qx[s]; r=float(dist[ys,xs].max())+18+48; n=len(tv.query_ball_point([xs.mean(),ys.mean()],r))
        allc.append(n)
        if t in nt: print(tag,'tile',t%10000*T,t//10000*T,'maxdist',round(float(dist[ys,xs].max()),1),'r',round(r,1),'nV',n)
    print(tag,'all tiles nV p5/p50',np.percentile(allc,5),np.percentile(allc,50))
