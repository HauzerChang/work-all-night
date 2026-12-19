# chunk440 r5:全件無害擾動 × tol 0/12 的 self/oh 新旗標數
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q85/v85/bc; A4=tools/mesh_gen/s4_data/chunk60/audit_440; O=/tmp/c440g; mkdir -p $O
python tools/mesh_gen/s4_orient_hist.py $D/layers_final $M --json $O/ohb.json >/dev/null
for MO in noise1 noise2 bright4 gamma95 blur05 jpeg90 sat5; do for S in 0 1; do
 [ $S = 1 ] && [ ${MO#noise} = $MO ] && continue
 python $A4/global_neg.py $D/layers_final $O/L $MO --seed $S
 python tools/mesh_gen/s4_orient_ghost.py $O/L /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --self-ref 18 --json $O/og.json >/dev/null 2>&1
 python tools/mesh_gen/s4_orient_hist.py $O/L $M --json $O/oh.json >/dev/null
 python - $O/og.json $O/ohb.json $O/oh.json $MO.$S <<'PY'
import json,sys; sys.path.insert(0,'tools/mesh_gen'); import s4_self_delta as sd
og,hb,hi,t=sys.argv[1:]; ref=json.load(open('/tmp/q85/base_s18.json')); new=json.load(open(og))
B=json.load(open(hb))['flag_tiles']; N=json.load(open(hi))['flag_tiles']
def ohn(tol): return [n[:3] for n in N if not any(max(abs(n[0]-b[0]),abs(n[1]-b[1]))<=tol for b in B)]
print(json.dumps({'t':t,'AC5g':new['AC5g'],'self12':sd.delta(ref,new,12,1,0)['sum_new'],'self0':sd.delta(ref,new,0,1,0)['sum_new'],'oh_n':len(N),'oh12':len(ohn(12)),'oh0':ohn(0)}))
PY
 rm -rf $O/L; done; done
