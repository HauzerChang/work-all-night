# 每個 sleeve 孔:把該孔像素加回 tails V(其餘 42 px 已移除)→ v84 曝光下 tails 新怪塊最大塊;找「可收子集」
import sys,json,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as W
from s4_exposure_census import lab
L3='tools/mesh_gen/s4_data/chunk60/rig_v83/layers_final'
man=json.load(open(L3+'/manifest.json')); p=next(q for q in man['parts'] if q['id']=='tails_mass')
C=W.load_part(L3,p); al=C[:,:,3]>=128; Lb=lab(np.ascontiguousarray(C[:,:,:3])); src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
z4=np.load('/tmp/q83/v84/expc/tails_mass.npz'); f4=z4['front']; cnt=z4['cnt']; dc=np.linalg.norm(Lb-src,axis=2)
J=[r for r in json.load(open('tools/mesh_gen/s4_data/chunk60/audit_435/judge_true_v83_line.json')) if r['part']=='sleeve_left' and r['verdict']=='leftover']
rem=np.load('/tmp/q83/diag.npz')['rem']; ry,rx=np.nonzero(rem)
def blob(keep):  # keep = 孔像素中仍當 V 的
    f=f4.copy(); f[keep]=False; H=al&f; V=al&~H; d=W.dring(Lb,V,H); we=H&(d>12)&(dc>=12)&((cnt*H)>0)
    we=cv2.morphologyEx(we.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,lb,st,_=cv2.connectedComponentsWithStats(we,connectivity=8)
    return int(st[1:,4].max()) if n>1 else 0, int(we.sum())
print('none-kept(v84)',blob(np.zeros_like(rem)),'all-kept(v83)',blob(rem))
# hole membership of rem pixels:nearest judge hole xy
hx=np.array([r['xy'] for r in J]); lab_=np.argmin(np.abs(rx[:,None]-hx[None,:,0])+np.abs(ry[:,None]-hx[None,:,1]),1)
out=[]
for k,r in enumerate(J):
    m=np.zeros_like(rem); m[ry[lab_==k],rx[lab_==k]]=True
    b=blob(m); out.append((r['xy'],int(m.sum()),b)); print('keep only',r['xy'],int(m.sum()),'->',b,flush=True)
json.dump(out,open('/tmp/q83/perhole.json','w'))
