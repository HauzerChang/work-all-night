"""S4 rig_v1: 原圖扣掉所有切件後的剩餘前景 → rest 層(GrabCut 前景分離)。
用法: python tools/mesh_gen/s4_rest_layer.py
輸出: s4_data/chunk60/rig_v1/rest_fg.png(全幅 RGBA)、rest_mask_debug.png
"""
import json, cv2, numpy as np, os
R='tools/mesh_gen/s4_data/chunk60/'
D=R+'cut_sam_v5_filled/'; O=R+'rig_v1/'
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png',cv2.IMREAD_UNCHANGED)[:,:,:3]
H,W=src.shape[:2]
m=json.load(open(D+'manifest.json'))
union=np.zeros((H,W),np.uint8)
for p in m['parts']:
    im=cv2.imread(D+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2]
    union[y:y+h,x:x+w]=np.maximum(union[y:y+h,x:x+w],(im[:,:,3]>20).astype(np.uint8))
gc=np.full((H,W),cv2.GC_PR_BGD,np.uint8)
gc[union>0]=cv2.GC_FGD
# 已知背景:畫框邊緣、頂部標題區
gc[:,:6]=gc[:,-6:]=cv2.GC_BGD; gc[:6,:]=gc[-4:,:]=cv2.GC_BGD
gc[:62,:]=np.where(union[:62,:]>0,cv2.GC_FGD,cv2.GC_BGD)
# 角色軀幹中心可能前景
cv2.ellipse(gc,(290,280),(55,70),0,0,360,cv2.GC_PR_FGD,-1)
bg=np.zeros((1,65));fg=np.zeros((1,65))
cv2.grabCut(src,gc,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
fgm=((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD)).astype(np.uint8)
rest=(fgm>0)&(union==0)
rest=cv2.morphologyEx(rest.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,cen=cv2.connectedComponentsWithStats(rest)
big=1+int(np.argmax(st[1:,4]))
keep=np.zeros_like(rest)
for i in range(1,n):
    # 主體連通塊 + 位於角色右半部的碎塊(左側碎塊經目視為暗背景誤判)
    if i==big or (st[i,4]>=150 and cen[i][0]>230): keep[lab==i]=1
# 墊層:rest 往切件底下延伸 UNDER px(實心 alpha),當部件轉動時的底色,並消除兩個半透明邊緣疊合的透縫
UNDER=10
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*UNDER+1,2*UNDER+1))
under=cv2.dilate(keep,k)&(union>0)
alpha=np.maximum(cv2.GaussianBlur(keep.astype(np.float32),(3,3),0),under.astype(np.float32))
alpha[keep>0]=1.0
out=np.dstack([src,(np.clip(alpha,0,1)*255).astype(np.uint8)])
os.makedirs(O,exist_ok=True); cv2.imwrite(O+'rest_fg.png',out)
dbg=src.copy(); dbg[keep>0]=(dbg[keep>0]*0.4+np.array([0,0,255])*0.6).astype(np.uint8)
cv2.imwrite(O+'rest_mask_debug.png',dbg)
print('rest px',int(keep.sum()),'components',[int(st[i,4]) for i in range(1,n) if st[i,4]>=150])
