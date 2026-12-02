"""S4 bridge 第三輪任務包(chunk 336,自主決策版)。
python tools/mesh_gen/s4_bridge_round3.py
- 歸檔第二輪 todo → briefs/round2_done/
- 08 leg_right:新遮罩 = 腿輪廓外 10px ∩ 兩靴(只貼靴口/靴筒邊,不再碰裙擺)
- 09 hair_main:小遮罩 = 髮輪廓外 8px ∩ (左袖/左手/尾巴),排除頭頸區 (x>220,y<260)
- 10 tails_under_hand:尾巴在左手/左袖後方的補墊(目前是 CPU telea,改請 GPT 畫毛)
- 11–13 tail_single_A/B/C:生成「單條完整狐尾」去背圖,供之後逐條上骨(解決尾毛天然縫隨整塊擺動的問題)
"""
import json,cv2,numpy as np,os,glob,shutil
R='tools/mesh_gen/s4_data/chunk60/';D=R+'cut_sam_v5_filled/';B=R+'bridge/'
H,W=898,460
m=json.load(open(D+'manifest.json'));P={p['id']:p for p in m['parts']}
def full(pid):
    p=P[pid];im=cv2.imread(D+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2]
    c=np.zeros((H,W,4),np.uint8);c[y:y+h,x:x+w]=im;return c
def A(pid): return full(pid)[:,:,3]>=128
def dil(a,r): return cv2.dilate(a.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
comp=cv2.imread(D+'composite.png',-1)
os.makedirs(B+'briefs/round2_done',exist_ok=True)
for f in [g for g in glob.glob(B+'briefs/todo/*.md') if '_r3' not in g and 'tail_single' not in g]: shutil.move(f,B+'briefs/round2_done/'+os.path.basename(f))
def preview(mask,rect=None):
    pv=comp[:,:,:3].copy()
    if mask is not None: pv[mask]=(pv[mask]*0.3+np.array([0,0,255])*0.7).astype(np.uint8)
    if rect: cv2.rectangle(pv,rect[:2],rect[2:],(0,0,255),3)
    return pv
HEAD='''images: {imgs}

# 任務 {no}:{title}

> 2D 遊戲角色插畫的 Spine 拆件補圖工作(九尾狐角色的{what}),純插畫色塊,無敏感內容。

**briefs/00_style.md 不適用本任務,請忽略。**
'''
FILL='''
## 輸入
- `ref/{id}.png`:要補的部件(RGBA,460x898,透明背景),從 `ref/composite.png` 切出。
- `ref/{id}_r3_mask.png`:需補區遮罩(白=重繪,黑=原樣保留),{px} px,約 x{x0}–{x1} / y{y0}–{y1}。這輪遮罩刻意縮小、貼著部件輪廓。
- `ref/{id}_r3_preview.png`:整張圖上紅色標出需補區。

## 要做什麼
{desc}
- 只延續 `{id}` 本身,不要畫進遮擋它的件。白色區是「被遮住的部件延伸」,不是新的獨立物件:**不要畫成浮在旁邊的條帶或色塊**。
- 顏色、光影、筆觸與既有像素無縫銜接;白色區之外原本透明就保持透明。

## 硬性要求
1. 輸出 RGBA PNG,460x898,座標與輸入完全相同(不裁切、不縮放、不位移)。
2. 遮罩黑區像素(含 alpha)與 `ref/{id}.png` 逐像素相同。
3. 邊緣 alpha 柔和過渡;不加背景、文字。

Save the result as `out/{id}_r3_filled.png`
'''
tasks=[]
def fill_task(no,pid,mask,title,what,desc):
    ys,xs=np.where(mask);px=int(mask.sum())
    cv2.imwrite(B+f'ref/{pid}.png',full(pid))
    cv2.imwrite(B+f'ref/{pid}_r3_mask.png',(mask*255).astype(np.uint8))
    cv2.imwrite(B+f'ref/{pid}_r3_preview.png',preview(mask))
    imgs=f'ref/{pid}.png,ref/{pid}_r3_mask.png,ref/{pid}_r3_preview.png,ref/composite.png'
    md=HEAD.format(imgs=imgs,no=no,title=title,what=what)+FILL.format(id=pid,px=px,x0=xs.min(),x1=xs.max(),y0=ys.min(),y1=ys.max(),desc=desc)
    fn=f'{no}_{pid}_r3.md';open(B+'briefs/todo/'+fn,'w').write(md)
    tasks.append({'no':no,'part':pid,'kind':'fill','hole_px':px,'brief':fn,'out':f'out/{pid}_r3_filled.png'})
cv2.imwrite(B+'ref/composite.png',comp)
# 08 leg_right
leg=A('leg_right');boots=A('boot_left')|A('boot_right')
m08=dil(leg,10)&~leg&boots
fill_task('08','leg_right',m08,'補圖 leg_right(第三輪:窄遮罩)','右腿',
 '右腿(淡粉膚色)伸進靴筒的部分。白色區是腿在靴口邊緣被靴子蓋住的一圈窄帶:把腿的膚色與陰影自然延伸過去,像是靴子拿掉後腿還在那裡。')
# 09 hair_main
hair=A('hair_main');occ=A('sleeve_left')|A('hand_left')|A('tails_mass')
m09=dil(hair,8)&~hair&occ
yy,xx=np.mgrid[:H,:W];m09&=~((xx>220)&(yy<260))
fill_task('09','hair_main',m09,'補圖 hair_main(第三輪:小遮罩)','銀紫長髮',
 '銀紫色長髮被左袖、左手、尾巴蓋住的髮絲末端。順著既有髮流方向延伸髮絲,保持細髮絲質感,不要畫成矩形色塊。')
# 10 tails_under_hand
t=A('tails_mass');front=A('hand_left')|A('sleeve_left')|A('sash_train')
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
m10=((cv2.morphologyEx(t.astype(np.uint8),cv2.MORPH_CLOSE,K)>0)|dil(t,22))&~t&front
fill_task('10','tails_mass',m10,'補圖 tails_mass(左手/左袖/披帛後方)','狐尾',
 '白色帶粉紅尖端的蓬鬆狐尾毛,被左手、左袖、披帛蓋住的部分。延續周圍毛流方向與白/粉漸層。')
# 11-13 單條狐尾生成
TAILS=[('A',(10,280,235,405),'最上方那條、從身體往左上甩出、尖端粉紅的狐尾'),
       ('B',(0,395,215,535),'第二條、往左水平延伸的狐尾'),
       ('C',(0,520,205,720),'第三條、往左下垂的狐尾')]
for i,(k,rect,desc) in enumerate(TAILS):
    no=str(11+i);pid=f'tail_single_{k}'
    cv2.imwrite(B+f'ref/{pid}_preview.png',preview(None,rect))
    cv2.imwrite(B+'ref/tails_mass.png',full('tails_mass'))
    imgs=f'ref/tails_mass.png,ref/{pid}_preview.png,ref/composite.png'
    md=HEAD.format(imgs=imgs,no=no,title=f'生成單條狐尾 {k}(去背)',what='單條尾巴')+f'''
## 輸入
- `ref/tails_mass.png`:九條狐尾黏在一起的整塊部件(RGBA,460x898)。
- `ref/{pid}_preview.png`:紅框標出要獨立出來的那一條:{desc}。紅框約 x{rect[0]}–{rect[2]} / y{rect[1]}–{rect[3]}。
- `ref/composite.png`:整張角色圖,參考畫風。

## 要做什麼
畫出**這一條狐尾的完整樣子**,單獨一條、去背:
- 位置、角度、大小、毛色與紅框內那條尾巴**完全對齊**(疊回原圖要重合),畫風、白毛+粉紅尖端漸層、毛流筆觸一致。
- 原圖中被其他尾巴、身體、披帛擋住的部分要補完整(尾巴根部延伸到約 x215,y520 的腰後方)。
- 只有這一條尾巴,其他尾巴、身體、背景都不要畫。

## 硬性要求
1. 輸出 RGBA PNG,460x898,座標與輸入相同;尾巴以外全透明。
2. 邊緣毛髮 alpha 柔和,不要硬邊或白邊。

Save the result as `out/{pid}_filled.png`
'''
    fn=f'{no}_{pid}.md';open(B+'briefs/todo/'+fn,'w').write(md)
    tasks.append({'no':no,'part':pid,'kind':'generate','rect':rect,'brief':fn,'out':f'out/{pid}_filled.png'})
json.dump(tasks,open(B+'tasks_round3.json','w'),ensure_ascii=False,indent=1)
print(json.dumps([(t['no'],t['part'],t.get('hole_px')) for t in tasks],ensure_ascii=False))
