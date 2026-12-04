"""S4 chunk353:漏切普查(GrabCut 認領 → 只留 rest-only)。
先對每件跑 `s4_grabcut_claim.py --dry --mask-png DIR/<id>.png`,再:
python tools/mesh_gen/s4_claim_census.py <layers_dir> DIR
claim 扣掉「任何前件 α≥128」的像素 = 真正留在 rest 的候選;同色鄰件(髮/毛/肌)會被 GrabCut 誤吞,需目視大塊。
校準:hand_right 修後 33(負對照);hand_left 14、sleeve_left 24、tag 9、earrings 3 → 無漏切。"""
import json,cv2,numpy as np,sys
L=sys.argv[1]; dd=sys.argv[2]; H,W=898,460
M=json.load(open(L+'/manifest.json'))
A={}
for p in M['parts']:
    im=cv2.imread(L+'/'+p['file'],-1); x,y=p['offset']; h,w=im.shape[:2]; a=np.zeros((H,W),np.uint8); a[y:y+h,x:x+w]=im[:,:,3]; A[p['id']]=a>=128
anyl=np.zeros((H,W),bool)
for k in A: anyl|=A[k]
for p in M['parts']:
    m=cv2.imread(f"{dd}/{p['id']}.png",0)>0
    orphan=m&~anyl
    n,lab,st,_=cv2.connectedComponentsWithStats(orphan.astype(np.uint8))
    big=sorted([(int(st[i,4]),int(st[i,0]),int(st[i,1]),int(st[i,2]),int(st[i,3])) for i in range(1,n)],reverse=True)[:3]
    print(f"{p['id']:18s} claim {int(m.sum()):6d} rest-only {int(orphan.sum()):5d} top {big}")
