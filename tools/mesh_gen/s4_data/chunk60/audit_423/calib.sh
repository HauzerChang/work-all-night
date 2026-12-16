# chunk423 校準:bash calib.sh <tag> "<synth args>" "<reorient args>"
set -e; A=tools/mesh_gen/s4_data/chunk60/audit_423; B=tools/mesh_gen/s4_data/chunk60/rig_v73/layers_final; W=/tmp/c423/$1; mkdir -p $W
python $A/synth.py $B /tmp/q73/bc $W/L $W/M $2 >/dev/null
python tools/mesh_gen/s4_orient_ghost.py $W/L /tmp/q73/v73/Idle --mask-dir $W/M --parts tails_mass --json $W/og0.json >/dev/null
python tools/mesh_gen/s4_hf_reorient.py $W/L tails_mass $W/M/sel.png $W/fix.png --mask-dir $W/M $3 >/dev/null
python $A/paste.py $W/L tails_mass $W/fix.png $W/LF >/dev/null
python tools/mesh_gen/s4_orient_ghost.py $W/LF /tmp/q73/v73/Idle --mask-dir $W/M --parts tails_mass --json $W/og1.json >/dev/null
echo "$1 pre $(python $A/evalsel.py $W/og0.json $W/M/sel.png) $(python $A/truth.py $B $W/L $W/M/sel.png)"
echo "$1 fix $(python $A/evalsel.py $W/og1.json $W/M/sel.png) $(python $A/truth.py $B $W/LF $W/M/sel.png)"
