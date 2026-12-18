# rig_v84(chunk 435 r4)— ❌ 負結果:sleeve_left 13 leftover 孔(43px)歸前件

- `build.sh` = rig_v83 + sleeve_left 13 孔(judge_true_v83_line.json leftover)。layers_final/eval 已刪(可由 build.sh 重建;需 v83 真渲染 setup)。
- setup 0px、AC12v ✅(真序下 .611 帶隨孔閉合;`audit_435/sleeve_probe.json`)、Idle AC5t_r .108→.100、AC1m 4/4,
  但全閘 REF=v83 **AC5w / AC5w_p40 ❌**(tails_mass weird blob 6→66 @[184,350,11,11];sum 140→341)。`gate_table_v83_v84.json`。
- `audit_435/sleeve_ac5w_probe.json`:**用 v84 曝光快取時連 v83 layers(none)也 ❌、逐孔 leave-one-out 全 ❌** → 回歸來自曝光側(tails `front` 只差 43px,但 `cnt` 差 2279px),
  不是 layers 的 ring 參照飢餓。下一步要查 cnt 變化機制再決定子集。
