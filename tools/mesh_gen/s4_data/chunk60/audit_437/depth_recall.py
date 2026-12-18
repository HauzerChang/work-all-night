# chunk437 r3:深度分層錯位移植召回 —— 島區(距 V 針孔小島 ≤40)vs 非島區,同「距主 V 深度」分箱比較 pin0 / pin64
# python audit_437/depth_recall.py <layers> <work> <expc> <out.json> [slot]
import sys,json,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
from s4_exposure_census import lab
from scipy.spatial import cKDTree
import argparse
Ly,WK,EC,OUT=sys.argv[1:5]; sid=sys.argv[5] if len(sys.argv)>5 else 'tails_mass'
man=json.load(open(Ly+'/manifest.json')); p=[q for q in man['parts'] if q['id']==sid][0]; src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
A=argparse.Namespace(layers=Ly,work=WK,anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache=EC)
C,L,hid,V,cnt=wf.slot_data(A,p,src,'/tmp'); al=C[:,:,3]>=128; ex=cnt>0
isl=wf.pin_islands(V,al,64); Vm=V&~isl
dmain=cv2.distanceTransform((~Vm).astype(np.uint8),cv2.DIST_L2,5); disl=cv2.distanceTransform((~isl).astype(np.uint8),cv2.DIST_L2,5)
ok=ex&(cv2.erode(hid.astype(np.uint8),np.ones((9,9),np.uint8))>0)
vy,vx=np.nonzero(Vm); tv=cKDTree(np.column_stack([vx,vy])); rng=np.random.default_rng(7)
BINS=[(0,20),(20,40),(40,70),(70,110),(110,999)]
Z=sys.argv[6].split(',') if len(sys.argv)>6 else ['island','other']; res={}
def pick(mask,n):
    ey,exx=np.nonzero(mask); out=[]
    for i in rng.permutation(len(ey))[:600]:
        y0,x0=int(ey[i]),int(exx[i]); near=tv.query_ball_point([x0,y0],60)
        far=np.setdiff1d(np.arange(len(vy)),tv.query_ball_point([x0,y0],120))
        if len(far)<30: continue
        cand=L[vy[far],vx[far]][::7]
        if len(near)>=30: dn,_=cKDTree(L[vy[near],vx[near]]).query(cand); cand=cand[dn>=25]
        if not len(cand): continue
        col=cand[rng.integers(len(cand))]; sq=np.zeros_like(V); sq[y0-3:y0+4,x0-3:x0+4]=True
        if (np.linalg.norm(src[sq]-col,axis=1)<12).mean()>0.5: continue
        out.append((y0,x0,col))
        if len(out)>=n: break
    return out
for zone in Z:
    zm=ok&((disl<=40) if zone=='island' else (disl>80))
    for b0,b1 in BINS:
        pos=pick(zm&(dmain>=b0)&(dmain<b1),12)
        if not pos: continue
        r={'n':len(pos)}
        for pin,hl in ((0,0),(64,0),(0,0.5),(0,0.3)):
            for pad in (40,48):
                wf.RING['pin']=pin; wf.RING['hl']=hl; wf.RING['pad']=pad; h=0
                for y0,x0,col in pos:
                    L2=L.copy(); L2[y0-3:y0+4,x0-3:x0+4]=col; sq=np.zeros_like(V); sq[y0-3:y0+4,x0-3:x0+4]=True
                    h+=int(((wf.dloc(L2,V,sq,0.15,al=al)>12)&sq).sum()>=25)
                r[f'pin{pin}_hl{hl}_p{pad}']=h
        res[f'{zone}_{b0}-{b1}']=r; print(zone,b0,b1,r,flush=True)
json.dump(res,open(OUT,'w'),indent=1)
