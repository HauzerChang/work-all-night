# chunk437 r6:--pin-diag 對照 —— v85 tails 曝光 H 注入 12×12 怪塊(離色域紫 / 遠處自身色移植),島區 vs 非島區,看 AC5w 判 ❌ 且 anchor_sensitive 是否 False
# python audit_437/calib_diag.py <layers> <work> <expc> <out.json>
import sys,json,os,shutil,subprocess,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
from s4_exposure_census import lab
from scipy.spatial import cKDTree
import argparse
Ly,WK,EC,OUT=sys.argv[1:5]; sid='tails_mass'
man=json.load(open(Ly+'/manifest.json')); p=[q for q in man['parts'] if q['id']==sid][0]; src=lab(cv2.imread('assets/jiuwei_yanlian_char_crop.png'))
A=argparse.Namespace(layers=Ly,work=WK,anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache=EC)
C,L,hid,V,cnt=wf.slot_data(A,p,src,'/tmp'); al=C[:,:,3]>=128; ex=cnt>0
isl=wf.pin_islands(V,al,64); dm=cv2.distanceTransform((~(V&~isl)).astype(np.uint8),cv2.DIST_L2,5); di=cv2.distanceTransform((~isl).astype(np.uint8),cv2.DIST_L2,5)
ok=cv2.erode((ex&hid).astype(np.uint8),np.ones((15,15),np.uint8))>0
rng=np.random.default_rng(3); vy,vx=np.nonzero(V); tv=cKDTree(np.column_stack([vx,vy])); res=[]
im0=cv2.imread(os.path.join(Ly,p['file']),-1); ox,oy=p['offset']
for zone in os.environ.get('ZONES','island,other').split(','):
    zm=ok&((di<=40) if zone=='island' else (di>80))&(dm>=float(os.environ.get('DMIN',10)))&(dm<float(os.environ.get('DMAX',60))); ey,exx=np.nonzero(zm)
    for k,i in enumerate(rng.permutation(len(ey))[:int(os.environ.get('NPOS',6))]):
        y0,x0=int(ey[i]),int(exx[i])
        if k%2==0: bgr=np.array([200,60,200],np.uint8)   # 離色域紫
        else:
            far=np.setdiff1d(np.arange(len(vy)),tv.query_ball_point([x0,y0],120)); j=far[rng.integers(len(far))]
            near=tv.query_ball_point([x0,y0],60); cand=far[::7]
            if len(near)>=30:
                dn,_=cKDTree(L[vy[near],vx[near]]).query(L[vy[cand],vx[cand]]); cand=cand[dn>=25]
            j=cand[rng.integers(len(cand))] if len(cand) else j; bgr=C[vy[j],vx[j],:3]
        T='/tmp/p6/cd'; shutil.rmtree(T,ignore_errors=True); shutil.copytree(Ly,T)
        im=im0.copy(); im[y0-oy-6:y0-oy+6,x0-ox-6:x0-ox+6,:3]=bgr; cv2.imwrite(os.path.join(T,p['file']),im)
        subprocess.run([sys.executable,'tools/mesh_gen/s4_weird_fill.py',T,'assets/jiuwei_yanlian_char_crop.png',WK,'--exp-cache',EC,'--slots',sid,'--pin-diag','64','--json','/tmp/p6/cd.json'],check=True,stdout=subprocess.DEVNULL)
        r=json.load(open('/tmp/p6/cd.json'))['slots'][sid]
        o={'zone':zone,'kind':'purple' if k%2==0 else 'transplant','xy':[x0,y0],'depth':round(float(dm[y0,x0]),1),'blob':r['weird_max_blob'],
           'fail':r['weird_max_blob']>40,'blob_pin':r.get('blob_pin'),'anchor_sensitive':r.get('anchor_sensitive')}
        res.append(o); print(o,flush=True)
json.dump(res,open(OUT,'w'),indent=1)
