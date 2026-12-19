"""chunk444 (i5):setup 可見「烤入髮絲」像素分類 —— kNN(Lab, k=7)對照 hair_main 不透明像素 vs tails 非遮罩不透明像素(同窗 ±60px),
另 L<45 = 暗緣。正/負對照:hair_main 自身 hold-out 像素(應判 hair)、tails 自身 hold-out(應判 fur)。
python i5_classify.py <layers> <vis.npy> <out.json> [--out-mask hair_mask.png]"""
import sys,json,cv2,numpy as np
L,VN,OUT=sys.argv[1:4]; OM=sys.argv[5] if len(sys.argv)>5 else None
m={p['id']:p for p in json.load(open(L+'/manifest.json'))['parts']}
def can(n):
  P=m[n];im=cv2.imread(L+'/'+P['file'],-1);c=np.zeros((898,460,4),np.uint8);x,y=P['offset'];c[y:y+im.shape[0],x:x+im.shape[1]]=im;return c
V=np.load(VN); t=can('tails_mass'); h=can('hair_main')
ys,xs=np.nonzero(V); win=np.zeros_like(V); win[max(ys.min()-60,0):ys.max()+60,max(xs.min()-60,0):xs.max()+60]=True
lt=cv2.cvtColor(np.ascontiguousarray(t[:,:,:3]),cv2.COLOR_BGR2LAB).astype(np.float32)
lh=cv2.cvtColor(np.ascontiguousarray(h[:,:,:3]),cv2.COLOR_BGR2LAB).astype(np.float32)
er=lambda a:cv2.erode(a.astype(np.uint8),np.ones((5,5),np.uint8))>0
HR=win&er(h[:,:,3]==255)&(lh[:,:,0]>=45); FR=win&er(t[:,:,3]==255)&~cv2.dilate(V.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&(lt[:,:,0]>=45)
rng=np.random.default_rng(0)
def split(M):
  yy,xx=np.nonzero(M);i=rng.permutation(len(yy));k=len(i)//5;return (yy[i[k:]],xx[i[k:]]),(yy[i[:k]],xx[i[:k]])
(htr,hte),(ftr,fte)=split(HR),split(FR)
Xh=lh[htr];Xf=lt[ftr]
X=np.vstack([Xh,Xf]);Y=np.r_[np.ones(len(Xh)),np.zeros(len(Xf))]
def knn(Q,k=7):
  out=[]
  for s in range(0,len(Q),400):
    d=((Q[s:s+400,None,:]-X[None])**2).sum(2);idx=np.argpartition(d,k,1)[:,:k];out.append(Y[idx].mean(1))
  return np.concatenate(out) if out else np.zeros(0)
ph=knn(lh[hte]);pf=knn(lt[fte])
q=lt[ys,xs];p=knn(q);dark=q[:,0]<45
cls=np.where(dark,'dark',np.where(p>0.5,'hair','fur'))
hm=np.zeros_like(V);hm[ys[cls=='hair'],xs[cls=='hair']]=True
from scipy import ndimage as nd
lab,n=nd.label(hm,np.ones((3,3)));sz=np.bincount(lab.ravel())[1:]
r={'n':int(V.sum()),'hair':int((cls=='hair').sum()),'fur':int((cls=='fur').sum()),'dark':int(dark.sum()),
 'calib':{'hair_holdout_as_hair':round(float((ph>0.5).mean()),3),'fur_holdout_as_hair':round(float((pf>0.5).mean()),3),'n_hair_ref':int(len(Xh)),'n_fur_ref':int(len(Xf))},
 'hair_components':sorted(sz.tolist(),reverse=True)[:10]}
if OM: cv2.imwrite(OM,(hm*255).astype(np.uint8))
json.dump(r,open(OUT,'w'),indent=1);print(json.dumps(r))
