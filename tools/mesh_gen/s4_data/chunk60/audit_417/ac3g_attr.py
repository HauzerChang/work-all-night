import cv2,numpy as np,glob,os,json,sys
R,C=sys.argv[1],sys.argv[2]; srcs=['hair_under','hair_under3b']
def seam(p,k=9):
    al=cv2.imread(p,-1)[:,:,3];fa=(al>=128).astype(np.uint8)
    g=(cv2.morphologyEx(fa,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))>0)&(fa==0);g[888:]=0;return g
tin=tout=0
for p in sorted(glob.glob(C+'/f[0-9][0-9].png')):
    f=os.path.basename(p)[:3]; rp=R+'/'+f+'.png'
    N=seam(p)&~(cv2.dilate(seam(rp).astype(np.uint8),np.ones((3,3),np.uint8))>0)&(cv2.imread(rp,-1)[:,:,3]>=128)
    fp=np.zeros(N.shape,bool)
    for s in srcs:
        a=cv2.imread(f'{R}/slots/{f}_{s}.png',-1); b=cv2.imread(f'{C}/slots/{f}_{s}.png',-1)
        if a is None: continue
        fp|=a[...,3].astype(int)-b[...,3].astype(int)>0
    fp=cv2.dilate(fp.astype(np.uint8),np.ones((3,3),np.uint8))>0
    tin+=int((N&fp).sum()); tout+=int((N&~fp).sum())
    if (N&~fp).any(): ys,xs=np.nonzero(N&~fp); print(f,'out',int((N&~fp).sum()),'at',int(xs.mean()),int(ys.mean()))
print(json.dumps(dict(new_in_fp=tin,new_out_fp=tout)))
