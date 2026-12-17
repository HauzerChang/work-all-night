import sys,glob,os,cv2,numpy as np
def inner(a,thr=200):
    m=(a>=thr).astype(np.uint8);ff=m.copy();msk=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8);cv2.floodFill(ff,msk,(0,0),2);return ff==0
def stats(f):
    a=cv2.imread(f,-1)[...,3];g=inner(a).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(g,connectivity=8)
    big=s[1:,4]>=300;thin=int(s[1:,4][~big].sum());return int(g.sum()),n-1,int(s[1:,4][big].sum()),thin
for d in sys.argv[1:]:
    fs=[os.path.join(d,'setup.png')]+sorted(glob.glob(d+'/f*.png'))
    for f in fs[:4]+fs[-1:]: print(d.split('/')[-2],os.path.basename(f),stats(f))
