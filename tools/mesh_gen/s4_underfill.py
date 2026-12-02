"""S4 rig_v1 底層補墊(CPU baseline):每個部件在「被前方部件蓋住、且位於自身輪廓閉包內」的區域,
用 cv2.inpaint(TELEA) 外擴補色,讓前方部件轉動時後方不露空。
python tools/mesh_gen/s4_underfill.py [--close 25]
輸出 s4_data/chunk60/rig_v1/layers/ (與 cut_sam_v5_filled 同名同 offset,manifest 複製) + underfill_report.json
"""
import json,cv2,numpy as np,os,shutil,argparse
ap=argparse.ArgumentParser();ap.add_argument('--close',type=int,default=25);ap.add_argument('--bleed',type=int,default=12);a=ap.parse_args()
R='tools/mesh_gen/s4_data/chunk60/';D=R+'cut_sam_v5_filled/';O=R+'rig_v1/layers/'
os.makedirs(O,exist_ok=True)
m=json.load(open(D+'manifest.json'));H,W=898,460
full={}
for p in m['parts']:
    im=cv2.imread(D+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2]
    c=np.zeros((H,W,4),np.uint8);c[y:y+h,x:x+w]=im;full[p['id']]=c
rep={}
BLEED_OVR={'tails_mass':22}
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(a.close,a.close))
for p in m['parts']:
    pid=p['id'];c=full[pid];al=(c[:,:,3]>=128).astype(np.uint8)
    front=np.zeros((H,W),bool)
    for q in m['parts']:
        if q['z']<p['z']: front|=full[q['id']][:,:,3]>=128
    # 輪廓閉包 ∪ 外擴 bleed px(墊到前方部件底下,前件/後件相對轉動時不露縫)
    bl=BLEED_OVR.get(pid,a.bleed)  # 離樞紐遠、擺幅大的件墊寬一點
    B=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*bl+1,2*bl+1))
    reg=((cv2.morphologyEx(al,cv2.MORPH_CLOSE,K)>0)|(cv2.dilate(al,B)>0))&(al==0)&front
    if reg.sum()>0:
        rgb=cv2.inpaint(c[:,:,:3],reg.astype(np.uint8),5,cv2.INPAINT_TELEA)
        c[:,:,:3]=np.where(reg[...,None],rgb,c[:,:,:3]);c[:,:,3]=np.where(reg,255,c[:,:,3])
    rep[pid]=int(reg.sum())
    x,y=p['offset'];ys,xs=np.where(c[:,:,3]>0)
    x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    cv2.imwrite(O+p['file'],c[y0:y1,x0:x1]);p['offset']=[int(x0),int(y0)];p['size']=[int(x1-x0),int(y1-y0)]
json.dump(m,open(O+'manifest.json','w'),ensure_ascii=False,indent=1)
json.dump(rep,open(R+'rig_v1/underfill_report.json','w'),indent=1)
print(rep)
