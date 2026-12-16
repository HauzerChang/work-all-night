"""修補區 L 偏移統計 + crops。python dl.py <ref_layers> <cand_layers> <mask.png> [crops.png]"""
import sys,json,cv2,numpy as np
sys.path.insert(0,'tools/mesh_gen'); import s4_orient_ghost as og
P=lambda l: next(p for p in json.load(open(l+'/manifest.json'))['parts'] if p['id']=='tails_mass')
r,c,mp=sys.argv[1:4]; m=cv2.imread(mp,0)>0; A=og.canvas(r,P(r)); B=og.canvas(c,P(c))
La=cv2.cvtColor(A[...,:3],cv2.COLOR_BGR2Lab)[...,0].astype(float)*100/255; Lb=cv2.cvtColor(B[...,:3],cv2.COLOR_BGR2Lab)[...,0].astype(float)*100/255
d=(Lb-La)[m]; ch=np.linalg.norm(B[...,:3].astype(float)-A[...,:3].astype(float),axis=2)[m]
# 黑斑:修後 L 低於該像素 5px 鄰域原 L 最小值 −5(新造出的比原本最暗還暗)
mn=cv2.erode(La.astype(np.float32),np.ones((5,5),np.uint8)); mx=cv2.dilate(La.astype(np.float32),np.ones((5,5),np.uint8))
dark=int(((Lb<mn-5)&m).sum()); bright=int(((Lb>mx+5)&m).sum())
print(json.dumps({'dL_p5':round(float(np.percentile(d,5)),1),'dL_p95':round(float(np.percentile(d,95)),1),'new_dark':dark,'new_bright':bright,'px':int(m.sum())}))
if len(sys.argv)>5:
    n,lb,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); tiles=[]
    for cc in np.argsort(-st[1:,4])[:6]+1:
        x,y,w,h,_=st[cc]; x0=min(max(0,x+w//2-40),380); y0=min(max(0,y+h//2-40),818)
        cr=lambda C: cv2.resize(C[y0:y0+80,x0:x0+80,:3],(240,240),interpolation=cv2.INTER_NEAREST)
        tiles.append(np.hstack([cr(A)]+[cr(og.canvas(q,P(q))) for q in sys.argv[5].split(',')]))
    cv2.imwrite(sys.argv[4],np.vstack(tiles))
