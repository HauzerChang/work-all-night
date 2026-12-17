#!/bin/bash
# chunk432 rig_v80 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v80/build.sh [out]
# = rig_v79/layers_final + 全件「setup 可見(未被更前件蓋)封閉針孔 ≤3px」歸前件(畫到該件為止的合成色,setup 合成 0px 變化)。
#   53px:sash_train 22、sleeve_left 14、pocket_under 5、head 3、hair_main 3、hfl 1、hand_left 1、hair_under 2、hair_under2 2。
#   ≥4px 的(hand_left 7/9px、sleeve 10px 等)不收:可能是合法指縫/布縫(chunk428 hfr r4 前例)。
D=tools/mesh_gen/s4_data/chunk60
ALL=$(python -c "import json;print(','.join(p['id'] for p in json.load(open('$D/rig_v79/layers_final/manifest.json'))['parts']))")
python tools/mesh_gen/s4_pinhole_reown.py $D/rig_v79/layers_final ${1:-$D/rig_v80/layers_final} --parts $ALL --visible-only --max 3
