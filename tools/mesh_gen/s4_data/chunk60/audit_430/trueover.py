import sys,glob,os,json,cv2,numpy as np
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'seethru_stats.py')).read().split('for d in')[0])
fr,spine=sys.argv[1],sys.argv[2]; slots=[s['name'] for s in json.load(open(spine+'/jiuwei.json'))['slots']]
for fn in sys.argv[3].split(','):
    T=np.ones((898,460))
    for sl in slots:
        p=f'{fr}/slots/{fn}_{sl}.png'
        if os.path.exists(p): T*=1-cv2.imread(p,-1)[...,3]/255.
    at=((1-T)*255).round().astype(np.uint8)
    def thin(a):
        g=inner(a).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(g,connectivity=8);sm=np.isin(l,np.where(s[:,4]<300)[0])&(l>0);return int(sm.sum()),int((sm&(a<64)).sum())
    print(fn,'frame-alpha thin/true-gap',thin(cv2.imread(f'{fr}/{fn}.png',-1)[...,3]),' true-over thin/true-gap',thin(at))
