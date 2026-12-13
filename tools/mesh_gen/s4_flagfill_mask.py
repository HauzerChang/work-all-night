#!/usr/bin/env python3
"""chunk407 (h2):AC5t_r flag tile → 補料像素遮罩。tile(16px,ac5t_r.json flag_tiles)內「曝光 ∩ 本件 α≥128」中補料(max_c|layer−原圖|>20 且 setup 被蓋)佔比 ≥ FR 才收;只輸出補料像素(=原圖的天然像素不動)。
python tools/mesh_gen/s4_flagfill_mask.py <layers> <exp.npz,...> <ac5t_r.json,...> <out_mask.png> <FR> [bake]
chunk408 第 6 參數 bake:反向 —— 收補料佔比 < FR 的 flag tile(= 幾乎全是原圖),輸出其中「= 原圖 ∩ hidden ∩ 曝光」像素
  (切圖時烤進件圖層的遮擋物:髮絲/髮間暗底,setup 被上層蓋;交 s4_hidden_merge 只收 setup 被蓋像素)。"""
import json,cv2,numpy as np,sys
D,EXP,RJ,OUT,FR=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],float(sys.argv[5]); BAKE=len(sys.argv)>6 and sys.argv[6]=='bake'
m=json.load(open(D+'/manifest.json'));P=next(p for p in m['parts'] if p['id']=='tails_mass')
im=cv2.imread(D+'/'+P['file'],-1);x0,y0=P['offset'];h,w=im.shape[:2]
c=np.zeros((898,460,4),np.uint8);c[y0:y0+h,x0:x0+w]=im
src=cv2.imread('assets/jiuwei_yanlian_char_crop.png')
ex=np.zeros((898,460),bool);hid=None
for e in EXP.split(','):
  d=np.load(e);ex|=d['exposed'];hid=d['hidden']
diff=np.abs(c[:,:,:3].astype(int)-src.astype(int)).max(2)
fill=(diff>20)&hid&(c[:,:,3]>=128)
M=np.zeros((898,460),bool);nt=0
for rj in RJ.split(','):
 for y,x in json.load(open(rj))['flag_tiles']:
  mm=ex[y:y+16,x:x+16]&(c[y:y+16,x:x+16,3]>=128); f=(mm&fill[y:y+16,x:x+16]).sum()/max(mm.sum(),1)
  if BAKE:
    if f<FR: M[y:y+16,x:x+16]|=mm&hid[y:y+16,x:x+16]&~fill[y:y+16,x:x+16]; nt+=1
  elif f>=FR: M[y:y+16,x:x+16]|=fill[y:y+16,x:x+16]; nt+=1
cv2.imwrite(OUT,(M*255).astype(np.uint8));print('tiles',nt,'px',M.sum())
