"""S4 chunk341:tails_mass 在前方布料(sleeve_left/sash_train/hand_left/hair_main)底下的「深墊」。
rig_v2 層的 tails 底墊只有 22px(s4_underfill),2× 布料擺動會露出更深處 → AC3s 101/49。
本工具:R = (所選前件 setup alpha) ∩ dilate(tails, bleed) ∩ ~tails ∩ setup 角色閉包,TELEA 外擴補色;
因 R ⊂ 前件 alpha,setup 外觀不變(AC1 不動),只在前件擺開時露出。
python tools/mesh_gen/s4_tails_underfill_v2.py --src <layers> --out <layers_out> [--bleed 48] [--fronts sleeve_left,sash_train,hand_left,hair_main]
"""
import json,cv2,numpy as np,os,shutil,argparse
ap=argparse.ArgumentParser();ap.add_argument('--src',default='tools/mesh_gen/s4_data/chunk60/rig_v2/layers')
ap.add_argument('--out',required=True);ap.add_argument('--bleed',type=int,default=48)
ap.add_argument('--fronts',default='sleeve_left,sash_train,hand_left,hair_main');ap.add_argument('--part',default='tails_mass')
ap.add_argument('--close',type=int,default=41)
a=ap.parse_args();S=a.src.rstrip('/')+'/';O=a.out.rstrip('/')+'/'
if os.path.abspath(S)!=os.path.abspath(O):
    os.makedirs(O,exist_ok=True)
    for f in os.listdir(S): shutil.copy(S+f,O+f)
m=json.load(open(O+'manifest.json'));H,W=898,460;full={}
for p in m['parts']:
    im=cv2.imread(S+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2]
    c=np.zeros((H,W,4),np.uint8);c[y:y+h,x:x+w]=im;full[p['id']]=c
P=next(p for p in m['parts'] if p['id']==a.part);c=full[a.part].copy();al=c[:,:,3]>=128
fr=np.zeros((H,W),bool)
for q in a.fronts.split(','): fr|=full[q][:,:,3]>=128
allfg=np.zeros((H,W),bool)
for k,v in full.items(): allfg|=v[:,:,3]>=128
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(a.close,a.close))
hull=cv2.morphologyEx(allfg.astype(np.uint8),cv2.MORPH_CLOSE,K)>0
B=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*a.bleed+1,2*a.bleed+1))
reg=fr&(cv2.dilate(al.astype(np.uint8),B)>0)&~al&hull
# 補色:只用 tails 自身可信像素(alpha≥128)當來源
src=c[:,:,:3].copy();unk=(~al).astype(np.uint8)
rgb=cv2.inpaint(src,unk,7,cv2.INPAINT_TELEA)
c[:,:,:3]=np.where(reg[...,None],rgb,c[:,:,:3]);c[:,:,3]=np.where(reg,255,c[:,:,3])
ys,xs=np.where(c[:,:,3]>0);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
cv2.imwrite(O+P['file'],c[y0:y1,x0:x1]);P['offset']=[int(x0),int(y0)];P['size']=[int(x1-x0),int(y1-y0)]
P.setdefault('notes','');P['notes']+=f' [s4_tails_underfill_v2: +{int(reg.sum())}px under {a.fronts} bleed {a.bleed}]'
json.dump(m,open(O+'manifest.json','w'),ensure_ascii=False,indent=1)
rep={'part':a.part,'added_px':int(reg.sum()),'bleed':a.bleed,'fronts':a.fronts,'new_offset':P['offset'],'new_size':P['size']}
json.dump(rep,open(O+'tails_underfill_v2_report.json','w'),indent=1);print(rep)
