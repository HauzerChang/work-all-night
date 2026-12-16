# chunk423 候選評估:bash cand.sh <tag> "<reorient args>" [mask]
set -e; A=tools/mesh_gen/s4_data/chunk60/audit_423; B=tools/mesh_gen/s4_data/chunk60/rig_v73; W=/tmp/r423/$1; mkdir -p $W; M=${3:-/tmp/q73/mask27.png}
python tools/mesh_gen/s4_hf_reorient.py $B/layers_final tails_mass $M $W/t.png --mask-dir /tmp/q73/bc $2 >$W/re.json
rm -rf $W/L; python tools/mesh_gen/s4_hidden_merge.py $B/layers_final $B/in/hid_tails.npz $W/t.png $W/L --slot tails_mass >/dev/null
python tools/mesh_gen/s4_orient_ghost.py $W/L /tmp/q73/v73/Idle --mask-dir /tmp/q73/bc --parts tails_mass --json $W/og.json >/dev/null
python tools/mesh_gen/s4_tex_coh.py $W/L /tmp/q73/v73 --exp-cache /tmp/q73/expc --slots tails_mass --json $W/ac5o.json >/dev/null
echo "$1 $(cat $W/re.json) AC5g $(python -c "import json;d=json.load(open('$W/og.json'))['parts']['tails_mass'];print(d['flag'],d['rate'],d['group'])") AC5o $(python -c "import json;d=json.load(open('$W/ac5o.json'))['slots']['tails_mass'];print(d['low'],d['rate'],d['max_group'],d['ok'])") $(python $A/dl.py $B/layers_final $W/L $M)"
