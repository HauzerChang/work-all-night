import sys,json,os,numpy as np,cv2
sys.path.insert(0,'tools/mesh_gen'); import s4_ridge_ghost as R
L=sys.argv[1]; M=sys.argv[2]
man=json.load(open(os.path.join(L,'manifest.json'))); P={p['id']:p for p in man['parts']}
tot=0; rows=[]
for pid,p in P.items():
    f=os.path.join(M,pid+'.npz')
    if p['z']<=0 or not os.path.exists(f): continue
    mk=dict(np.load(f)); C=R.canvas(L,p); al=C[...,3]>=128
    ale,nxg,nyg,ys,xs,nx,ny=R.gamma(mk,al,2)
    if len(ys)==0: continue
    band=np.zeros(al.shape,bool)
    for t in np.arange(0,2.01,0.5):
        xi=np.clip(np.round(xs-nx*t).astype(int),0,459); yi=np.clip(np.round(ys-ny*t).astype(int),0,897); band[yi,xi]=True
    band&=mk['front']&al
    ex=band&mk['exposed']
    # okH per gamma pixel with different criteria
    tt=np.arange(0,7.0); E=(ale&mk['front']&mk['exposed']).astype(np.float32)
    fr=R.samp(E,xs[:,None]-nx[:,None]*tt,ys[:,None]-ny[:,None]*tt,cv2.INTER_NEAREST)
    rows.append((pid,len(ys),int(band.sum()),int(ex.sum()),int((fr.mean(1)>=.7).sum()),int((fr[:,:3].mean(1)>=.67).sum()), int(mk['exposed'].sum()), list(mk.keys())))
    tot+=ex.sum()
for r in sorted(rows,key=lambda r:-r[3]): print(r[:7], 'share %.3f'%(r[3]/max(1,tot)))
print('keys',rows[0][7])
