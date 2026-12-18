import json,sys
from collections import defaultdict
S=defaultdict(lambda: defaultdict(float))
for l in open(sys.argv[1]):
    t,j=l.split(' ',1); r=json.loads(j); m=t.split('.')[1]; s=S[m]; s['n']+=1; s['B']+=r['blocks']
    for k in ('t1','self','oh','old','new'): s[k]+=r[k]; s[k+'_out']+=r[k+'_out']
for m,s in S.items():
    print(m, {k:round(s[k]/s['B'],2) for k in ('t1','self','oh','old','new')}, 'out/run', {k:round(s[k+'_out']/s['n'],1) for k in ('old','new')})
