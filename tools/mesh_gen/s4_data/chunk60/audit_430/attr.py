import sys,glob,os,json,cv2,numpy as np,collections
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'seethru_stats.py')).read().split('for d in')[0])
fr,spine=sys.argv[1],sys.argv[2]; frames=sys.argv[3].split(',')
slots=[s['name'] for s in json.load(open(spine+'/jiuwei.json'))['slots']]
C=collections.Counter(); single=collections.Counter(); tot=0
for fn in frames:
    a=cv2.imread(f'{fr}/{fn}.png',-1)[...,3];g=inner(a).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(g,connectivity=8)
    seam=np.isin(l,np.where(s[:,4]<300)[0])&(l>0)&(a>=64)
    A={sl:cv2.imread(f'{fr}/slots/{fn}_{sl}.png',-1)[...,3] for sl in slots if os.path.exists(f'{fr}/slots/{fn}_{sl}.png')}
    ys,xs=np.where(seam);tot+=len(ys)
    for y,x in zip(ys,xs):
        pres=[sl for sl in slots if sl in A and A[sl][y,x]>=8]
        if len(pres)>=2: C[(pres[-2],pres[-1])]+=1   # top two in draw order (front last)
        else: single[tuple(pres)]+=1
print('seam px(a>=64)',tot,'frames',len(frames))
for k,v in C.most_common(18): print(' back/front',k,v)
print('single/none',single.most_common(6))
