"""S4 chunk341:切件「游離碎片」歸屬修正。SAM 切件常留下與本體不相連的小碎片(例:hair_main 在尾巴凹口的 83px 髮絲),
上骨後碎片跟著本體的骨頭擺動,遠離它實際所在的鄰件 → 在凹口拉出裂縫(rig_v3 2× 布料 AC3s 101/49 的主因)。
規則:每件的連通塊中,非最大塊且 面積 ≤ --max-px 且 ≤ --max-frac×最大塊、且與最大塊距離 ≥ --min-gap px 者 = 游離碎片;
改歸「碎片外圍 3px 環內接觸像素最多的其他件」(像素原色搬過去,alpha 取聯集)。只回報不改:--dry。
python tools/mesh_gen/s4_fragment_reassign.py --src <layers> --out <layers_out> [--only hair_main] [--dry]
"""
import json,cv2,numpy as np,os,shutil,argparse
ap=argparse.ArgumentParser();ap.add_argument('--src',required=True);ap.add_argument('--out')
ap.add_argument('--max-px',type=int,default=400);ap.add_argument('--max-frac',type=float,default=0.02)
ap.add_argument('--min-gap',type=float,default=15);ap.add_argument('--only',default='');ap.add_argument('--dry',action='store_true')
a=ap.parse_args();S=a.src.rstrip('/')+'/'
m=json.load(open(S+'manifest.json'));H,W=898,460;full={}
for p in m['parts']:
    im=cv2.imread(S+p['file'],-1);x,y=p['offset'];h,w=im.shape[:2]
    c=np.zeros((H,W,4),np.uint8);c[y:y+h,x:x+w]=im;full[p['id']]=c
ring=np.ones((7,7),np.uint8);moves=[]
for p in m['parts']:
    pid=p['id']
    if a.only and pid not in a.only.split(','): continue
    al=(full[pid][:,:,3]>=128).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(al)
    if n<=2: continue
    big=1+int(np.argmax(st[1:,4]));dmain=cv2.distanceTransform((lab!=big).astype(np.uint8),cv2.DIST_L2,3)
    for k in range(1,n):
        if k==big: continue
        fm=lab==k;area=int(st[k,4]);gap=float(dmain[fm].min())
        if area>a.max_px or area>a.max_frac*st[big,4] or gap<a.min_gap: continue
        rg=(cv2.dilate(fm.astype(np.uint8),ring)>0)&~fm
        cand={q:int(((full[q][:,:,3]>=128)&rg).sum()) for q in full if q!=pid}
        to=max(cand,key=cand.get)
        if cand[to]==0: continue
        moves.append({'from':pid,'to':to,'px':area,'bbox':[int(v) for v in st[k,:4]],'gap_to_main':round(gap,1),'contact':cand[to]})
        if not a.dry:
            sel=fm&(full[pid][:,:,3]>0)|((cv2.dilate(fm.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(full[pid][:,:,3]>0)&(lab==0))
            tgt=full[to];put=sel&(tgt[:,:,3]<full[pid][:,:,3])
            tgt[put]=full[pid][put];full[pid][sel]=0
print(json.dumps(moves,ensure_ascii=False))
if a.dry or not moves: raise SystemExit
O=a.out.rstrip('/')+'/'
if os.path.abspath(S)!=os.path.abspath(O):
    os.makedirs(O,exist_ok=True)
    for f in os.listdir(S): shutil.copy(S+f,O+f)
for p in m['parts']:
    if p['id'] not in {mv['from'] for mv in moves}|{mv['to'] for mv in moves}: continue
    c=full[p['id']];ys,xs=np.where(c[:,:,3]>0);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    cv2.imwrite(O+p['file'],c[y0:y1,x0:x1]);p['offset']=[int(x0),int(y0)];p['size']=[int(x1-x0),int(y1-y0)]
json.dump(m,open(O+'manifest.json','w'),ensure_ascii=False,indent=1)
json.dump(moves,open(O+'fragment_reassign_report.json','w'),ensure_ascii=False,indent=1)
