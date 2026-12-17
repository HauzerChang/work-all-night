# sweep.sh tag "hf args" : build_var → quick AC5t_r → tails/skirt 紋理閘
D=tools/mesh_gen/s4_data/chunk60; export NODE_PATH=$(npm root -g); t=$1; shift
HFA="$*" bash $D/audit_431/build_var.sh /tmp/v431/$t /tmp/b431 > /tmp/v431/$t.b 2>&1 || { echo BUILD FAIL; tail /tmp/v431/$t.b; exit 1; }
Q=/tmp/q431 RIGD=$D/rig_v78 bash $D/rig_v78/quick_ac5t.sh /tmp/v431/$t $t > /tmp/v431/$t.q 2>&1
bash $D/audit_431/texgates.sh /tmp/v431/$t > /tmp/v431/$t.graw 2>&1
python - $t <<'PY' > /tmp/v431/$t.g
import sys,ast
t=sys.argv[1]
for l in open('/tmp/v431/%s.graw'%t):
    k,ok,rest=l.split(' ',2); d=ast.literal_eval(rest); m=d['tails_mass']
    keys={'AC5p_knn':('max_blob','flat_tiles'),'AC5w':('weird_max_blob','weird_exp'),'AC5o':('low','max_group'),'AC5L':('line_H',)}[k]
    print(t,k,ok,{q:m.get(q) for q in keys},'skirt_ok',d['skirt'].get('ok',''))
PY
grep -h e_cap /tmp/v431/$t.b; cat /tmp/v431/$t.q /tmp/v431/$t.g
