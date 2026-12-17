import sys,glob,cv2,numpy as np
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'seethru_stats.py')).read().split('for d in')[0])
d=sys.argv[1];fs=sorted(glob.glob(d+'/f*.png'));r=[]
for f in fs:
    a=cv2.imread(f,-1)[...,3];g=inner(a).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(g,connectivity=8);sm=np.isin(l,np.where(s[:,4]<300)[0])&(l>0);r.append((sm.sum(),(sm&(a<64)).sum()))
r=np.array(r);su=cv2.imread(d+'/setup.png',-1)[...,3];g=inner(su).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(g,connectivity=8)
print(sys.argv[2],'PMA thin mean',int(r[:,0].mean()),'max',r[:,0].max(),'gap<64 mean',int(r[:,1].mean()),'setup thin',int((np.isin(l,np.where(s[:,4]<300)[0])&(l>0)).sum()))
