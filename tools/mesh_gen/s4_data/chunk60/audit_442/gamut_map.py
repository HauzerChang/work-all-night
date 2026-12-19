# chunk442 (p7) r3:每個曝光 H tile 的「ring 色域覆蓋率」= 本件全域 V 色(抽樣)中,離該 tile 閘 ring 內 V 色 <12 的比例。
# 高覆蓋 = 本件任何自身色搬過來都「局部合理」→ 錯位移植結構性盲(不是島錨造成)。另報 off-gamut(別件色,離 ring ≥30)注入召回。
# python audit_442/gamut_map.py <layers> <work> <expc> <out.json> <out.png> [slot]
import sys,json,numpy as np,cv2,argparse
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
from s4_exposure_census import lab
from scipy.spatial import cKDTree
Ly,WK,EC,OUT,PNG=sys.argv[1:6]; sid=sys.argv[6] if len(sys.argv)>6 else 'tails_mass'
man=json.load(open(Ly+'/manifest.json')); src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
A=argparse.Namespace(layers=Ly,work=WK,anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache=EC)
p=[q for q in man['parts'] if q['id']==sid][0]
C,L,hid,V,cnt=wf.slot_data(A,p,src,'/tmp'); al=C[:,:,3]>=128; ex=cnt>0
isl=wf.pin_islands(V,al,64); Vm=V&~isl
dmain=cv2.distanceTransform((~Vm).astype(np.uint8),cv2.DIST_L2,5); disl=cv2.distanceTransform((~isl).astype(np.uint8),cv2.DIST_L2,5)
dall=cv2.distanceTransform((~V).astype(np.uint8),cv2.DIST_L2,5)
ay,ax=np.nonzero(V); ta=cKDTree(np.column_stack([ax,ay]))
rng=np.random.default_rng(3); pal=L[ay,ax][rng.choice(len(ay),min(3000,len(ay)),replace=False)]
# 別件色池(off-gamut 候選)
oth=[]
for q in man['parts']:
    if q['id']==sid or q['id'].startswith('hair_under'): continue
    Cq=wf.load_part(Ly,q); m=Cq[:,:,3]>=128
    if m.sum()<50: continue
    Lq=lab(np.ascontiguousarray(Cq[:,:,:3]))[m]; oth.append(Lq[rng.choice(len(Lq),min(300,len(Lq)),replace=False)])
oth=np.concatenate(oth)
T=24; tiles=[]
qy,qx=np.nonzero(hid); tid=(qy//T)*10000+(qx//T)
for t in np.unique(tid):
    s=tid==t; ys,xs=qy[s],qx[s]
    if not ex[ys,xs].any(): continue
    r=float(dall[ys,xs].max())+T*.75+48; idx=ta.query_ball_point([xs.mean(),ys.mean()],r)
    kd=cKDTree(L[ay[idx],ax[idx]]); cov=float((kd.query(pal)[0]<12).mean())
    do,_=kd.query(oth); offg=float((do>=30).mean())
    cy,cx=int(ys.mean()),int(xs.mean())
    zone='island' if disl[cy,cx]<=40 else ('other' if disl[cy,cx]>80 else 'mid')
    tiles.append(dict(ty=int(t//10000),tx=int(t%10000),zone=zone,dmain=round(float(dmain[cy,cx]),1),r=round(r,1),nref=len(idx),
                      n_isl=int(isl[ay[idx],ax[idx]].sum()),cov=round(cov,3),offg=round(offg,3),exp=int(ex[ys,xs].sum())))
def summ(sel):
    if not sel: return None
    c=np.array([t['cov'] for t in sel]); o=np.array([t['offg'] for t in sel])
    return dict(n=len(sel),cov_med=round(float(np.median(c)),3),cov_p90=round(float(np.percentile(c,90)),3),frac_cov_ge_95=round(float((c>=.95).mean()),3),offg_med=round(float(np.median(o)),3),exp_px=int(sum(t['exp'] for t in sel)))
S={}
for z in ['island','mid','other']:
    for b0,b1 in [(0,20),(20,40),(40,70),(70,999)]:
        S[f'{z}_{b0}-{b1}']=summ([t for t in tiles if t['zone']==z and b0<=t['dmain']<b1])
for k,v in S.items(): print(k,v)
# 盲區 = cov ≥ .95 的曝光 tile
blind=[t for t in tiles if t['cov']>=.95]
print('blind tiles',len(blind),'exp px',sum(t['exp'] for t in blind),'of',sum(t['exp'] for t in tiles),'| island share',sum(1 for t in blind if t['zone']=='island'))
vis=cv2.imread('assets/jiuwei_yanlian_char_crop.png'); ov=vis.copy()
for t in tiles:
    c=(0,0,255) if t['cov']>=.95 else (0,200,255) if t['cov']>=.8 else (0,200,0)
    cv2.rectangle(ov,(t['tx']*T,t['ty']*T),(t['tx']*T+T-1,t['ty']*T+T-1),c,-1)
vis=cv2.addWeighted(vis,.55,ov,.45,0); vis[isl]=(255,0,255)
cv2.imwrite(PNG,vis)
json.dump(dict(slot=sid,summary=S,blind_n=len(blind),blind_exp=sum(t['exp'] for t in blind),tiles=tiles),open(OUT,'w'))
