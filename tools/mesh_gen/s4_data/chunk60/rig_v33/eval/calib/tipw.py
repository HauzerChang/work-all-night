import json,sys,numpy as np
sk=json.load(open(sys.argv[1]+'/jiuwei.json')); V=json.load(open(sys.argv[2]))['slots']['hair_main']
bn=[b['name'] for b in sk['bones']]
att=[a for s in sk['skins'] for k,v in s['attachments'].items() if k=='hair_main' for a in v.values()][0]
v=att['vertices']; i=0; W=[]
while i<len(v):
  n=int(v[i]); i+=1; d={}
  for _ in range(n): d[bn[int(v[i])]]=d.get(bn[int(v[i])],0)+v[i+3]; i+=4
  W.append(d)
P0=np.array(V['frames'][0]).reshape(-1,2); y=P0[:,1]
lo,hi=np.percentile(y,20),np.percentile(y,80)
for nm,m in [('root',y>=hi),('tip',y<=lo)]:
  idx=np.nonzero(m)[0]; agg={}
  for k in idx:
    for b,w in W[k].items(): agg[b]=agg.get(b,0)+w/len(idx)
  print(nm,len(idx),'y',round(y[m].min()),round(y[m].max()),{k:round(x,2) for k,x in sorted(agg.items(),key=lambda t:-t[1])})
print('n',len(W),'y range',y.min(),y.max())
