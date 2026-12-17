# texgates.sh <layers> : tails_mass/skirt 紋理閘(共用 /tmp/b431/q 曝光快取;綁定同 v78)
L=$1; W=${W:-/tmp/b431/q}; C=$W/expc_ac5w; O=ORIG; ORIG=assets/jiuwei_yanlian_char_crop.png
for k in knn; do python tools/mesh_gen/s4_flat_patch.py $L $W --exp-cache $C --fallback knn --slots tails_mass,skirt --json /tmp/t431_knn.json >/dev/null; done
python tools/mesh_gen/s4_weird_fill.py $L $ORIG $W --exp-cache $C --slots tails_mass,skirt --json /tmp/t431_w.json >/dev/null
python tools/mesh_gen/s4_tex_coh.py $L $W --exp-cache $C --slots tails_mass,skirt --json /tmp/t431_o.json >/dev/null
python tools/mesh_gen/s4_long_line.py $L $W --exp-cache $C --slots tails_mass,skirt --json /tmp/t431_L.json >/dev/null
python - <<PY
import json
for k,f in [('AC5p_knn','/tmp/t431_knn.json'),('AC5w','/tmp/t431_w.json'),('AC5o','/tmp/t431_o.json'),('AC5L','/tmp/t431_L.json')]:
    r=json.load(open(f)); print(k, r.get(k.split('_')[0]), {s:{q:v for q,v in d.items() if not isinstance(v,(list,dict))} for s,d in r['slots'].items()})
PY
