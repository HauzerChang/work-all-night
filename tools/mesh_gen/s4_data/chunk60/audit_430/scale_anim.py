import json,sys,shutil,os
src,dst,k,anim=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
os.makedirs(dst,exist_ok=True)
for f in os.listdir(src): shutil.copy(os.path.join(src,f),dst)
j=json.load(open(os.path.join(src,'jiuwei.json')));a=j['animations'][anim]
for b,tl in a.get('bones',{}).items():
    for typ,keys in tl.items():
        for kf in keys:
            if typ=='rotate': kf['angle']=kf.get('angle',0)*k
            elif typ in('translate','shear'): kf['x']=kf.get('x',0)*k; kf['y']=kf.get('y',0)*k
            elif typ=='scale': kf['x']=1+(kf.get('x',1)-1)*k; kf['y']=1+(kf.get('y',1)-1)*k
json.dump(j,open(os.path.join(dst,'jiuwei.json'),'w'))
