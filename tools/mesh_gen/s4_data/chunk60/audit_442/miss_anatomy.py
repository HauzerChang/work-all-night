# chunk442 (p7) r1:島區 vs 非島區錯位移植的「漏判解剖」—— 每個正對照記:命中、ring 半徑(是否被島錨小)、
# 移植色到 ring 內「島 V」/「主 V」色的最近距離(哪一類參照把它洗白)。
# python audit_442/miss_anatomy.py <layers> <work> <expc> <out.json> [n_per_bin] [seed] [ctrl=main|all]
import sys,json,numpy as np,cv2,argparse
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
from s4_exposure_census import lab
from scipy.spatial import cKDTree
Ly,WK,EC,OUT=sys.argv[1:5]; N=int(sys.argv[5]) if len(sys.argv)>5 else 24; SEED=int(sys.argv[6]) if len(sys.argv)>6 else 7
CTRL=sys.argv[7] if len(sys.argv)>7 else 'main'
man=json.load(open(Ly+'/manifest.json')); p=[q for q in man['parts'] if q['id']=='tails_mass'][0]; src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
A=argparse.Namespace(layers=Ly,work=WK,anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache=EC)
C,L,hid,V,cnt=wf.slot_data(A,p,src,'/tmp'); al=C[:,:,3]>=128; ex=cnt>0
isl=wf.pin_islands(V,al,64); Vm=V&~isl
dmain=cv2.distanceTransform((~Vm).astype(np.uint8),cv2.DIST_L2,5); disl=cv2.distanceTransform((~isl).astype(np.uint8),cv2.DIST_L2,5)
dall=cv2.distanceTransform((~V).astype(np.uint8),cv2.DIST_L2,5)
ok=ex&(cv2.erode(hid.astype(np.uint8),np.ones((9,9),np.uint8))>0)
Vc=Vm if CTRL=='main' else V
vy,vx=np.nonzero(Vm); tv=cKDTree(np.column_stack([vx,vy]))
cy_,cx_=np.nonzero(Vc); tc=cKDTree(np.column_stack([cx_,cy_]))
ay,ax=np.nonzero(V); ta=cKDTree(np.column_stack([ax,ay])); isA=isl[ay,ax]
T=24; res={}; PASS=[]
rng=np.random.default_rng(SEED); BINS=[(20,40),(40,70)]
def pick(mask,n):
    ey,exx=np.nonzero(mask); out=[]
    for i in rng.permutation(len(ey))[:1500]:
        y0,x0=int(ey[i]),int(exx[i]); near=tc.query_ball_point([x0,y0],60)
        far=np.setdiff1d(np.arange(len(vy)),tv.query_ball_point([x0,y0],120))
        if len(far)<30: continue
        cand=L[vy[far],vx[far]][::7]
        if len(near)>=30: dn,_=cKDTree(L[cy_[near],cx_[near]]).query(cand); cand=cand[dn>=25]
        if not len(cand): continue
        if CTRL=='ring':
            ty,tx=y0//T,x0//T; tm=np.zeros_like(V); tm[ty*T:(ty+1)*T,tx*T:(tx+1)*T]=True; tm&=hid; ys,xs=np.nonzero(tm)
            rr=float(dall[ys,xs].max())+T*.75+48; ri=ta.query_ball_point([xs.mean(),ys.mean()],rr)
            c0=L[vy[far],vx[far]][::7]; dr,_=cKDTree(L[ay[ri],ax[ri]]).query(c0); PASS.append(float((dr>=25).mean())); cand=c0[dr>=25]
            if not len(cand): continue
        col=cand[rng.integers(len(cand))]; sq=np.zeros_like(V); sq[y0-3:y0+4,x0-3:x0+4]=True
        if (np.linalg.norm(src[sq]-col,axis=1)<12).mean()>0.5: continue
        out.append((y0,x0,col))
        if len(out)>=n: break
    return out
for zone in ['island','other']:
    zm=ok&((disl<=40) if zone=='island' else (disl>80))
    for b0,b1 in BINS:
        rows=[]
        for y0,x0,col in pick(zm&(dmain>=b0)&(dmain<b1),N):
            wf.RING.update(pin=0,hl=0,pad=48)
            L2=L.copy(); L2[y0-3:y0+4,x0-3:x0+4]=col; sq=np.zeros_like(V); sq[y0-3:y0+4,x0-3:x0+4]=True
            d=wf.dloc(L2,V,sq,0.15,al=al); hit=int(((d>12)&sq).sum()>=25)
            # 閘真實 tile:Q=hid 全部 → tile 半徑用 tile 內全部 H 的 max dist
            ty,tx=y0//T,x0//T; tm=np.zeros_like(V); tm[ty*T:(ty+1)*T,tx*T:(tx+1)*T]=True; tm&=hid
            ys,xs=np.nonzero(tm); r_all=float(dall[ys,xs].max())+T*.75+48; r_main=float(dmain[ys,xs].max())+T*.75+48
            idx=ta.query_ball_point([xs.mean(),ys.mean()],r_all); idx=np.array(idx)
            ci=L[ay[idx],ax[idx]]; ii=isA[idx]
            dI=float(np.linalg.norm(ci[ii]-col,axis=1).min()) if ii.any() else 999.
            dM=float(np.linalg.norm(ci[~ii]-col,axis=1).min()) if (~ii).any() else 999.
            # 主 V 在大(主錨)半徑下的最近色距 —— pin 情境
            idx2=np.array(ta.query_ball_point([xs.mean(),ys.mean()],r_main)); m2=~isA[idx2]
            dM2=float(np.linalg.norm(L[ay[idx2[m2]],ax[idx2[m2]]]-col,axis=1).min())
            rows.append(dict(y=y0,x=x0,hit=hit,frac=round(float(((d>12)&sq).sum())/49,2),r_all=round(r_all,1),r_main=round(r_main,1),
                             n_isl=int(ii.sum()),n_main=int((~ii).sum()),dI=round(dI,1),dM=round(dM,1),dM_big=round(dM2,1),dsq=round(float(dall[y0,x0]),1)))
        k=f'{zone}_{b0}-{b1}'; res[k]=rows; pr=float(np.mean(PASS)) if PASS else None; PASS.clear()
        h=sum(r['hit'] for r in rows); miss=[r for r in rows if not r['hit']]
        why={'isl':sum(1 for r in miss if r['dI']<=12 and r['dM']>12),'main':sum(1 for r in miss if r['dM']<=12 and r['dI']>12),'both':sum(1 for r in miss if r['dM']<=12 and r['dI']<=12),'neither':sum(1 for r in miss if r['dM']>12 and r['dI']>12)}
        print(k,'n',len(rows),'hit',h,'miss_by',why,'r_all med',np.median([r['r_all'] for r in rows]),'r_main med',np.median([r['r_main'] for r in rows]),'cand_pass',pr,flush=True)
json.dump(res,open(OUT,'w'),indent=1)
