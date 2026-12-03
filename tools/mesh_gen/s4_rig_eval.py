"""S4 rig_v1 評估器(Idle 動畫自我驗收)。
python tools/mesh_gen/s4_rig_eval.py <frames_dir> [--tag r1]
AC1 setup 保真:setup.png 與原圖在角色前景的平均色差 ≤ 6(0-255)、alpha IoU ≥ 0.97
AC2 loop 閉合:f00 與最後一幀最大像素差 ≤ 2
AC3 不穿幫:每幀「setup 內部且被閉運算(9px)包住、卻透明」的縫隙像素 ≤ 150,且無 ≥40px 的連通洞
AC3b 淨增縫:每幀被包住的透明縫總量 − setup 自身縫總量 ≤ 150(排除尾毛間天然縫隨擺動移位的誤判)
AC3s 接縫(主閘,chunk338):有 slots/(PER_SLOT=1 渲染)時,洞像素扣掉「任一 slot 自身內部天然縫(該 slot 本幀 alpha 9px 閉運算−自身)」
    = 部件之間真正裂開的縫;再剔除離本幀外輪廓 ≤5px 的元件(凹角輪廓變化,非透光裂縫);每幀 ≤ 60 px 且最大連通 < 25。校準見 knowledge/s4-rig-v2-chain.md
AC4 有在動:臉部光流中位數峰值 ∈ [0.8,4] px、尾巴區 p95 ∈ [1.5,10] px(待機幅度;光流以已知平移 1/2/4px 校準過)
    chunk341:有 slots/setup_tails_mass.png 時,tails 改量 tails_mass 單獨渲染(per-slot,mask=setup alpha);整圖版存 amp.tails_img
輸出:<frames_dir>/sheet.png(洞=洋紅)、idle.gif、report.json
"""
import sys,glob,json,cv2,numpy as np,argparse
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('d')
# chunk342:第二支動畫(Tail_Swish 等)用不同的「有在動」意圖區間;預設 = Idle 原門檻
ap.add_argument('--tails-range',default=None,help='lo,hi(per-slot px);預設 Idle [2.2,14.75]')
ap.add_argument('--face-range',default='0.8,4')
ap.add_argument('--setup-gap-ref',type=int,default=None,help='chunk344:AC3b 基準改用此 setup 縫量(orphan claim 補回原圖洞後 setup 縫變小,用補前 rig 的 setup_gap_px 當基準;另以 s4_gap_delta.py 逐幀驗 0 新增)')
a=ap.parse_args();d=a.d.rstrip('/')
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png')
fr=[cv2.imread(f,-1) for f in sorted(glob.glob(d+'/f*.png'))]
su=cv2.imread(d+'/setup.png',-1)
sa=su[:,:,3]>=128
# 參考前景 = 切件聯集 ∪ rest
ref=cv2.imread('tools/mesh_gen/s4_data/chunk60/rig_v1/rest_fg.png',-1)[:,:,3]>=128
import json as J
D='tools/mesh_gen/s4_data/chunk60/cut_sam_v5_filled/';m=J.load(open(D+'manifest.json'))
for p in m['parts']:
    im=cv2.imread(D+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2];ref[y:y+h,x:x+w]|=im[:,:,3]>=128
iou=(sa&ref).sum()/max(1,(sa|ref).sum())
both=sa&ref
cd=float(np.abs(su[:,:,:3].astype(int)-src.astype(int))[both].mean())
loop=int(np.abs(fr[0].astype(int)-fr[-1].astype(int)).max())
inner=cv2.erode(sa.astype(np.uint8),np.ones((7,7),np.uint8))>0
inner[888:,:]=False  # 原圖底邊裁切線,不算穿幫
def gaps(img):
    fa=(img[:,:,3]>=128).astype(np.uint8)
    g=(cv2.morphologyEx(fa,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0)&(fa==0);g[888:]=False
    return int(g.sum())
g_setup=gaps(su)
if a.setup_gap_ref is not None: g_setup=max(g_setup,a.setup_gap_ref)
net=[]
holes=[];hole_masks=[];seams=[];seam_masks=[];seam_comps=[];DEPTH=5.0
for f in fr:
    fa=(f[:,:,3]>=128).astype(np.uint8)
    closed=cv2.morphologyEx(fa,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0
    hm=inner&closed&(fa==0)  # 被部件包住的縫/洞(外輪廓擺動不算)
    n,lab,st,_=cv2.connectedComponentsWithStats(hm.astype(np.uint8))
    big=int(st[1:,4].max()) if n>1 else 0
    holes.append((int(hm.sum()),big));hole_masks.append(hm);net.append(gaps(f)-g_setup)
    sl=sorted(glob.glob(f'{d}/slots/f{len(hole_masks)-1:02d}_*.png'))
    if sl:
        nat=np.zeros_like(hm)
        for q in sl:
            qa=(cv2.imread(q,-1)[:,:,3]>=128).astype(np.uint8)
            nat|=(cv2.morphologyEx(qa,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0)&(qa==0)
        sm=hm&~nat
        # 深度濾:縫元件到「本幀閉包外」的最大距離 ≤ DEPTH 者 = 凹角輪廓變化(閉運算橋接的外輪廓缺口),非內部裂縫
        dep=cv2.distanceTransform(closed.astype(np.uint8),cv2.DIST_L2,3)
        n2,lab2,st2,_=cv2.connectedComponentsWithStats(sm.astype(np.uint8))
        for k in range(1,n2):
            if dep[lab2==k].max()<=DEPTH: sm[lab2==k]=False
        n2,_,st2,cen2=cv2.connectedComponentsWithStats(sm.astype(np.uint8))
        seam_comps.append(sorted([[int(st2[k,4]),int(cen2[k,0]),int(cen2[k,1])] for k in range(1,n2)],reverse=True)[:6])
        seams.append((int(sm.sum()),int(st2[1:,4].max()) if n2>1 else 0));seam_masks.append(sm)
g0=cv2.cvtColor(su[:,:,:3],cv2.COLOR_BGR2GRAY)
REG={'head':(230,60,345,230),'tails':(10,300,250,880),'hair':(20,120,260,470)}
amp={k:0.0 for k in REG};amp['face_med']=0.0
for f in fr:
    g=cv2.cvtColor(f[:,:,:3],cv2.COLOR_BGR2GRAY)
    fl=cv2.calcOpticalFlowFarneback(g0,g,None,0.5,3,15,3,5,1.2,0)
    mag=np.linalg.norm(fl,axis=2)
    amp['face_med']=max(amp['face_med'],float(np.median(mag[110:200,250:320])))
    for k,(x0,y0,x1,y1) in REG.items():
        msk=sa[y0:y1,x0:x1]
        if msk.any(): amp[k]=max(amp[k],float(np.percentile(mag[y0:y1,x0:x1][msk],95)))
# AC4 per-slot(chunk341):tails 只量 tails_mass slot 自己的渲染(前方披帛/袖擺動不污染);整圖版留作 tails_img 參考
TS='tails_mass';amp['tails_img']=amp['tails']
def slot_flow_p95(nm):
    s0=cv2.imread(f'{d}/slots/setup_{nm}.png',-1)
    if s0 is None: return None
    def g(im):
        al=im[:,:,3:]/255.;return cv2.cvtColor((im[:,:,:3]*al+bgc0*(1-al)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    m0=s0[:,:,3]>=128;G0=g(s0);best=0.0
    # 只量 setup 時「可見」的該 slot 像素(扣掉被其他 slot 蓋住的底墊;底墊大小不該改變 AC4)
    for q in glob.glob(f'{d}/slots/setup_*.png'):
        if q.endswith(f'setup_{nm}.png'): continue
        m0&=~(cv2.imread(q,-1)[:,:,3]>=128)
    for i in range(len(fr)):
        q=cv2.imread(f'{d}/slots/f{i:02d}_{nm}.png',-1)
        if q is None: continue
        mag=np.linalg.norm(cv2.calcOpticalFlowFarneback(G0,g(q),None,0.5,3,15,3,5,1.2,0),axis=2)
        best=max(best,float(np.percentile(mag[m0],95)))
    return best
bgc0=np.array([40,30,36],np.float32)
_t=slot_flow_p95(TS)
TLO,THI=1.5,10.0
if _t is not None:
    # 門檻換算:同一尾巴動作(r6base–r12 tails 動畫相同)下 per-slot(setup 可見像素)恆 14.65、整圖框 9.93–11.5(被前方布料/底墊污染)
    # → 係數 k=14.65/9.93=1.475;原意圖 [1.5,10] 等價 [2.2,14.75]。位移校準:平移 2/4/8/16px → p95 2.0/4.0/8.0/16.0
    amp['tails']=_t;amp['tails_src']=0.0;TLO,THI=2.2,14.75
if a.tails_range: TLO,THI=map(float,a.tails_range.split(','))
FLO,FHI=map(float,a.face_range.split(','))
ac={'AC1_setup':bool(cd<=6 and iou>=0.97),'AC2_loop':loop<=2,
    'AC3_holes':all(h<=150 and b<40 for h,b in holes),
    'AC3b_net_gap':max(net)<=150,
    'AC3s_seams':(all(h<=60 and b<25 for h,b in seams) if seams else None),
    'AC4_motion':bool(FLO<=amp['face_med']<=FHI and (TLO<=amp['tails']<=THI))}
rep={'color_diff':round(cd,2),'iou':round(float(iou),4),'loop_maxdiff':loop,'holes_per_frame':holes,'setup_gap_px':g_setup,'net_gap_per_frame':net,'seams_per_frame':seams,'seam_comps_per_frame':seam_comps,'amp_p95':{k:round(v,2) for k,v in amp.items()},'AC':ac}
json.dump(rep,open(d+'/report.json','w'),indent=1)
if seam_masks: np.savez_compressed(d+'/seam_masks.npz',m=np.array(seam_masks))  # chunk342:給 s4_rig_seam_carry.py
# sheet
th=[]
bgc=np.array([40,30,36],np.float32)
def comp(f,hm=None):
    al=f[:,:,3:]/255.;o=(f[:,:,:3]*al+bgc*(1-al)).astype(np.uint8)
    if hm is not None: o[hm]=(255,0,255)
    return o
n_=len(fr)-1;idx=[0,n_//4,n_//2,3*n_//4]
row=[comp(su)]+[comp(fr[i],(seam_masks or hole_masks)[i]) for i in idx]
sheet=np.hstack([cv2.resize(r,(230,449)) for r in row])
cv2.imwrite(d+'/sheet.png',sheet)
ims=[Image.fromarray(cv2.cvtColor(cv2.resize(comp(f),(230,449)),cv2.COLOR_BGR2RGB)) for f in fr[:-1]]
ims[0].save(d+'/idle.gif',save_all=True,append_images=ims[1:],duration=int(3000/len(ims)),loop=0)
print(json.dumps(rep,ensure_ascii=False))
