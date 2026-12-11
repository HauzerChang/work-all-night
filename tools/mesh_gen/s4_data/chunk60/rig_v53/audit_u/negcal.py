import sys, json, argparse, tempfile, zlib, os
sys.path.insert(0, 'tools/mesh_gen')
import cv2, numpy as np
import s4_weird_fill as wf
from s4_exposure_census import lab, own_ref
from s4_mimic_depth_audit import x_mask, blob
LY='tools/mesh_gen/s4_data/chunk60/rig_v53/layers_final'; W='/tmp/w53/final'
src = lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
man=json.load(open(LY+'/manifest.json')); A=argparse.Namespace(layers=LY,work=W,anims='Idle,Head_Tilt,Arm_Sway,Tail_Swish'.split(','),exp_cache=W+'/expc_ac5w'); tmp=tempfile.mkdtemp()
R=int(sys.argv[1]) if len(sys.argv)>1 else 40
res={}
for p in man['parts']:
    sid=p['id']
    if sid.startswith('hair_under'): continue
    C,L,hid,V,cnt=wf.slot_data(A,p,None,tmp)
    inner=cv2.erode(V.astype(np.uint8),np.ones((2*R+1,2*R+1),np.uint8))>0
    # 留半圓/盤可部分在 V 邊上:用 V 內中心 + 盤∩V
    cy,cx=np.nonzero(V)
    if V.sum()<3*R*R: continue
    rng=np.random.default_rng(zlib.crc32(sid.encode())+7)
    out={'none':[0,0,0],'ring':[0,0,0]}
    for i in rng.choice(len(cy),min(16,len(cy)),replace=False):
        disc=np.zeros(V.shape,np.uint8); cv2.circle(disc,(int(cx[i]),int(cy[i])),R,1,-1); disc=disc.astype(bool)&V
        if disc.sum()<200: continue
        V2=V&~disc; ref,ok=own_ref(L,V2); s2=src.copy(); s2[disc]=L[disc]  # 天然:補料=真值(原圖色)
        sh=np.zeros_like(V)
        for fb in ('none','ring'):
            m=x_mask(L,V2,disc,s2,sh,ok,ref,fb)&~ok; b=blob(m,0)
            out[fb][0]+=1; out[fb][1]+=int(b>40); out[fb][2]+=int(m.sum()); out[fb].append(int((disc&~ok).sum())) if fb=='ring' else None
    res[sid]=out; print(sid, out, flush=True)
json.dump(res,open(f'/tmp/negcal_{R}.json','w'))
