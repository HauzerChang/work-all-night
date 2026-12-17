# rig_v81(chunk 433)— setup 可見 ≥4px 殘孔歸前件 + 底墊件畫序修正

- layers = `bash tools/mesh_gen/s4_data/chunk60/rig_v81/build.sh`:rig_v80 + sash_train 5 孔(41px)、sleeve_left (140,393) 10px、hand_left (178,457)(179,459) 16px 歸前件(合成色);
  hair_under / hair_under2 / pocket_under 還原成 rig_v79(chunk432 依錯誤畫序把它們的孔填成前件色;它們在 Spine 真畫序在最後面)。
- 裁定工具:`audit_433/seam_judge.py`(真畫序;校準 `audit_433/calib.py`:0 交叉誤判)。
- 綁定/曲線/時窗 = v80(cfg_final.json 只改 layers)。
- 全閘(`audit_433/fullgate.sh`,REF=v80):379 項 **0 回歸**(r1 AC1f×4 ❌ 來自 sleeve (184,452) → r3 排除後 AC1f 重跑 ✅);AC1m 4/4;setup 0px。
- quick AC5t_r:.108/.086/.069/.049(旗標數 ≤ v80)。
- 健檢:`Q=/tmp/q81 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v81 bash tools/mesh_gen/s4_data/chunk60/rig_v81/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v81/layers_final v81`
