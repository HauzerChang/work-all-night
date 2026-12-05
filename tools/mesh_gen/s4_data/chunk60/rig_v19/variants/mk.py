# usage: mk.py base.json out.json variant
import json,sys
c=json.load(open(sys.argv[1])); E=json.load(open('/tmp/s4w/edges_ht.json')); v=sys.argv[3]
def ch(slot): return next(x for x in c['chains'] if x['slot']==slot)
def P(*ks): return [p for k in ks for p in E[k]]
exec(open('/tmp/s4w/scr/v_'+v+'.py').read())
json.dump(c,open(sys.argv[2],'w'),indent=1,ensure_ascii=False)
