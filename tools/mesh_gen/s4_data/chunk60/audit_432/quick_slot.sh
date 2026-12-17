# chunk432: quick_ac5t + SLOT env(預設 tails_mass)
# quick.sh <layers> <tag> [anims]: build with cfg layers override → AC5t_r per anim
L=$1; T=$2; RT=/tmp/rt/spine-webgl.js; D=${RIGD:-tools/mesh_gen/s4_data/chunk60/rig_v79}
mkdir -p ${Q:-/tmp/q62}
python -c "import json;c=json.load(open('$D/cfg_final.json'));c['layers']='$L';json.dump(c,open('${Q:-/tmp/q62}/cfg_$T.json','w'))"
for A in ${3:-Idle Head_Tilt Arm_Sway Tail_Swish}; do N=24; [ $A = Idle ] && N=12; W=${Q:-/tmp/q62}/$T/$A
python tools/mesh_gen/s4_rig_build_v2.py --cfg ${Q:-/tmp/q62}/cfg_$T.json --out $W/spine >/dev/null
PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $W/spine $W/fr $RT $N $A >/dev/null
ALL=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/spine/jiuwei.json'))['slots']))")
node tools/mesh_gen/s4_rig_vertex_dump.js $W/spine $W/verts_all.json $RT $ALL $N $A >/dev/null
python tools/mesh_gen/s4_exposed_hidden.py $L $W/spine $W/verts_all.json $W/fr --slot ${SLOT:-tails_mass} --out $W/fr/exp.npz >/dev/null
python tools/mesh_gen/s4_texture_gate.py $L $W/fr/exp.npz --ref-src assets/jiuwei_yanlian_char_crop.png --shift 4 --key AC5t_r --png $W/ac5t.png --json $W/ac5t_r.json | python -c "import json,sys;r=json.load(sys.stdin);print('$T $A AC5t_r',r['AC5t_r'],'rate',r['rate'],'gate',r['gate'],'flag',r['flagged'],'dead',r['dead'],'crack',r['crack'],'streak',r['streak'])"
done
