# rig_v83(chunk 435)— 真序 + 線稿內 1px 孔規則 → hair_main 3 孔歸前件

- layers = `bash tools/mesh_gen/s4_data/chunk60/rig_v83/build.sh`:rig_v82 + `s4_pinhole_reown --parts hair_main --max 40 --visible-only --spine --setup-dir --judge audit_435/judge_true_v82_line.json`
  (hair_main (29,282)/(44,316)/(197,326) 各 1px;前兩個靠新 `seam_judge --line-px 2`(線稿內孔規則,`audit_435/calib_line.py` 52 假孔 NEG 0 誤判)。
- 需 v82 真渲染 setup(`S82` 預設 /tmp/q82/v82/Idle):先跑 rig_v82 健檢 quick_ac5t(Idle 即可)。
- 真渲染 setup diff vs v82 **0px**;`s4_draw_order` bad_true_rest 0;動作幀每幀 ≤12px 變化,全在 3 孔處(`audit_435/motion_v82_v83.png`:髮線稿上的粉點消失)。
- 全閘(`audit_435/fullgate.sh`,REF=v82):**379 項 0 回歸**、AC1m 4/4。quick AC5t_r Idle .108(= v82)。
- 健檢:`Q=/tmp/q83 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v83 bash tools/mesh_gen/s4_data/chunk60/rig_v83/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v83/layers_final v83`
