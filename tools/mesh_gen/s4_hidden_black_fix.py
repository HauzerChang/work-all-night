"""S4 chunk341:AC7「隱藏底墊黑斑」閘 + 修正。
病因:rig_v1 s4_underfill 的 cv2.inpaint mask 只給補區,部件外的透明像素(RGB=0)被當已知來源 → 底墊滲黑;
setup 時被前件蓋住看不到,前件擺動才露出黑塊(rig_v3 r9 起即存在,2.5× 時袖口/手緣明顯)。
AC7:每件「alpha≥128 且 max(RGB)<10 且 setup 被前件蓋住」像素數(天然黑件 --natural 除外)總和 ≤ --tol(預設 20)。
修正:inpaint mask = 透明 ∪ 黑斑(1px 外擴且 max<40 的暗邊一併),只以部件自身可信像素外推。
python tools/mesh_gen/s4_hidden_black_fix.py --src <layers> [--out <layers_out>] [--natural boot_left,boot_right]
(無 --out = 只量 AC7)
"""
import json,cv2,numpy as np,os,shutil,argparse
ap=argparse.ArgumentParser();ap.add_argument('--src',required=True);ap.add_argument('--out')
ap.add_argument('--natural',default='boot_left,boot_right');ap.add_argument('--tol',type=int,default=20)
a=ap.parse_args();S=a.src.rstrip('/')+'/';nat=set(a.natural.split(','))
m=json.load(open(S+'manifest.json'));H,W=898,460;full={}
for p in m['parts']:
    im=cv2.imread(S+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2]
    c=np.zeros((H,W,4),np.uint8);c[y:y+h,x:x+w]=im;full[p['id']]=c
front=np.zeros((H,W),bool);rep={};fixmask={}
for p in sorted(m['parts'],key=lambda p:p['z']):
    c=full[p['id']];al=c[:,:,3]>=128
    blk=al&(c[:,:,:3].max(2)<10)&front
    if p['id'] not in nat and blk.any():
        rim=(cv2.dilate(blk.astype(np.uint8),np.ones((3,3),np.uint8))>0)&al&front&(c[:,:,:3].max(2)<40)
        fixmask[p['id']]=blk|rim
    rep[p['id']]=0 if p['id'] in nat else int(blk.sum())
    front|=al
tot=sum(rep.values());res={'AC7_hidden_black':tot<=a.tol,'total':tot,'per_part':{k:v for k,v in rep.items() if v}}
if a.out:
    O=a.out.rstrip('/')+'/'
    if os.path.abspath(S)!=os.path.abspath(O):
        os.makedirs(O,exist_ok=True)
        for f in os.listdir(S): shutil.copy(S+f,O+f)
    for p in m['parts']:
        if p['id'] not in fixmask: continue
        x,y=p['offset'];im=cv2.imread(S+p['file'],-1);h,w=im.shape[:2]
        fm=fixmask[p['id']][y:y+h,x:x+w];unk=((im[:,:,3]<128)|fm).astype(np.uint8)
        rgb=cv2.inpaint(np.ascontiguousarray(im[:,:,:3]),unk,7,cv2.INPAINT_TELEA)
        im[:,:,:3]=np.where(fm[...,None],rgb,im[:,:,:3]);cv2.imwrite(O+p['file'],im)
        p.setdefault('notes','');p['notes']+=f' [s4_hidden_black_fix: {int(fm.sum())}px 隱藏黑斑重補]'
    json.dump(m,open(O+'manifest.json','w'),ensure_ascii=False,indent=1)
    res['fixed_px']={k:int(v.sum()) for k,v in fixmask.items()}
    json.dump(res,open(O+'hidden_black_report.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False))
