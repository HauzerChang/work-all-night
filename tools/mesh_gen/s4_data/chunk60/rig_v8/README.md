# rig_v8(chunk 345)— AC6v2 + 第三支動畫 Head_Tilt + rest_head + hair 底墊帶
- `cfg_final.json` = rig_v7 + `rest_head`(y≤180 綁 head)+ `rest_fg`/`layers` = 本目錄(hair_main 底墊帶 band 6)+ extra anim `Head_Tilt`。
- 重產 layers/rest_fg:`bash underlay.sh 6 <out>`(輸入 rig_v7/layers + rig_v1/rest_fg.png)。
- 一鍵:`EVAL_ARGS="--face-range 2,14" bash tools/mesh_gen/s4_data/chunk60/rig_v8/run.sh final <spine-webgl.js> <work> Head_Tilt 24`;
  Swish:`EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" ... Tail_Swish 24`;Idle:省略 EVAL_ARGS、`Idle 12`。
- 校準:`calib_ac6v2.py` → `calib_ac6v2.json`。cfg_h1–h5s:輪次(h4 = final,指向 /tmp 的版本以 cfg_final 為準)。
- 版本比較:`python tools/mesh_gen/s4_gap_delta.py <ref fr> <new fr> --opaque-only`。
