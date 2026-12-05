#!/bin/bash
# chunk358 rig_v21 layers 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v21/build.sh [out_dir=rig_v21/layers_final] [mode=final|r1|r2]
# 基底 rig_v20/layers_final(需先 rig_v20/build.sh);+ hair_under 底墊件(s4_underlay.py):
#  hair_main 在 v20 r1 被搬走的粉尾尖(old=rig_v18/layers_final)處,setup 被 tails_mass 蓋住;尾巴擺走 → 透底(AC9c 抓到)。
#  r1 = 實心 + 2px 環(setup 漏 157px ❌)  r2 = 限 setup 已被蓋處(setup 0 差,但 f19 成「留在原地的暗粉殘影」+ 直邊)
#  final(r3) = r2 + --no-pink + --feather 10(α 依距髮不透明區淡出 → 像髮後暗底延伸,無殘影)
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v21/layers_final}; M=${2:-final}
X=""; [ $M = final ] && X="--feather 10 --no-pink"
python tools/mesh_gen/s4_underlay.py --layers $D/rig_v20/layers_final --out $O --from hair_main --cover tails_mass --roi 10,260,70,340 --name hair_under --old $D/rig_v18/layers_final $X
