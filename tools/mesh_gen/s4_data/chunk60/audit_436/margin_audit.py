# chunk436 r4:AC5w 邊際普查 —— 曝光 H 中 d_loc ∈ (thr-2, thr] 且 dc≥12 的像素(差 <2 Lab 就變 weird),open 後最大塊。
# python audit_436/margin_audit.py <layers> <work> <expc_dir> [slots]
import sys,json,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as W
from s4_exposure_census import lab
L,WK,EC=sys.argv[1:4]; sl=sys.argv[4].split(',') if len(sys.argv)>4 else ['tails_mass','boot_right','skirt','hair_main','leg_left']
man=json.load(open(L+'/manifest.json')); src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png')); out={}
for p in man['parts']:
    if p['id'] not in sl: continue
    C=W.load_part(L,p); al=C[:,:,3]>=128; z=np.load(f"{EC}/{p['id']}.npz"); H=al&z['front']; V=al&~H; ex=(z['cnt']*H)>0
    Lb=lab(np.ascontiguousarray(C[:,:,:3])); d=W.dring(Lb,V,H); dc=np.linalg.norm(Lb-src,axis=2)
    nm=ex&(d>10)&(d<=12)&(dc>=12); m=cv2.morphologyEx((nm|(ex&(d>12)&(dc>=12))).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    n,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    out[p['id']]={'near_px':int(nm.sum()),'blob_if_thr10':int(st[1:,4].max()) if n>1 else 0}
    print(p['id'],out[p['id']],flush=True)
json.dump(out,open('/tmp/q83/margin.json','w'),indent=1)
