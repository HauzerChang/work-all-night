# rig_v11(chunk 348)— x=330 垂直切線:rest_sleeve_r 左緣第二錨綁 chest(AC11v)
- `cfg_final.json`(= b2)= rig_v10 final + chain `rest_sleeve_r` 加 `anchor2: [{bone: chest, line: [[330,225],[330,520]], s_scale: 60}]`
  (`s4_rig_build_v2.py` 新功能:f2 = 1 − smoothstep(d/s_scale),線上 100% chest、60px 外 0;原權重按 1−f2 縮放)。
- 新閘 **AC11v** `tools/mesh_gen/s4_vcut_slip.py <spine_dir> <verts_all.json> --x 330,331`:幾何精確(region 雙線性 / mesh 重心),
  切線上兩層位移差 slip ≤ 0.5px。影像 phaseCorrelate 版在剛體層對照就有 1.67px 雜訊 → 棄。
- 一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v11/run.sh final <spine-webgl.js> <work> Arm_Sway 24`
  (run.sh 尾端加 AC11v;AC8 加量 rest_sleeve_r,改讀 verts_all.json;其他動畫參數同 rig_v8)。AC10t:`ghost_t.sh`(同 rig_v10)。
- 輪次:v10(正對照,Arm_Sway slip 5.54 / Idle 2.96)、b1 s_scale 40、**b2 s_scale 60(final)**、b3 24、b4 90 —— 見 `knowledge/s4-rig-v11-vcut.md`。
