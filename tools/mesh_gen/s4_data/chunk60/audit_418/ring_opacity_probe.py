import cv2,numpy as np,glob,os,sys
R,Cd,srcs=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
def seam(al,k=9):
    fa=(al>=128).astype(np.uint8)
    g=(cv2.morphologyEx(fa,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))>0)&(fa==0);g[888:]=0;return g
for p in sorted(glob.glob(Cd+'/f[0-9][0-9].png')):
    f=os.path.basename(p)[:3]; ar=cv2.imread(f'{R}/{f}.png',-1)[...,3]; ac=cv2.imread(p,-1)[...,3]
    fp=np.zeros(ar.shape,bool)
    for s in srcs:
        a=cv2.imread(f'{R}/slots/{f}_{s}.png',-1); b=cv2.imread(f'{Cd}/slots/{f}_{s}.png',-1)
        if a is not None: fp|=a[...,3].astype(int)-(0 if b is None else b[...,3].astype(int))>0
    fp=cv2.dilate(fp.astype(np.uint8),np.ones((3,3)))>0
    F=(ar>=128)&(ac<128)&fp
    N=seam(ac)&~(cv2.dilate(seam(ar).astype(np.uint8),np.ones((3,3)))>0)&(ar>=128)
    if not N.any(): continue
    n,lab=cv2.connectedComponents(F.astype(np.uint8),connectivity=8)
    for k in range(1,n):
        m=lab==k; nn=int((N&m).sum())
        if nn==0: continue
        for r in (2,4):
            ring=(cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0)&~m
            print(f,'comp',k,'size',int(m.sum()),'newseam',nn,f'r{r} opaque_frac',round(float((ac[ring]>=128).mean()),2), end=' ')
        ys,xs=np.nonzero(m); print('at',int(xs.mean()),int(ys.mean()))
    out=N&~F
    if out.any(): print(f,'newseam outside freed',int(out.sum()))
