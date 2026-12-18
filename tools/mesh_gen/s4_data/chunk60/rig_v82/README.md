# rig_v82(chunk 434)— 真畫序重驗後修回 chunk428 偏色 18px

- layers = `bash tools/mesh_gen/s4_data/chunk60/rig_v82/build.sh`:rig_v81 + `recolor_patch.json`(skirt 13 + belt 5 px)。
- 由來:新 `tools/mesh_gen/s4_draw_order.py`(真 slot 序 + rest_*,近似合成 vs 真渲染 setup **0px**;舊 −z 序 100,875px)。
  真渲染逐版 setup diff:只有 v76→v77(chunk428 crack_reown)改了 23px;其中 18px(v76 α≥250)偏離原圖 dE 0→6–13 →
  `audit_434/recolor_true.py` 由後到前把頂層件 RGB 改回 v76 真渲染色。剩 5px = v76 α<250 透底修補(保留)。
- 結果:v82 真渲染 setup vs v76 只差那 5px;23px dE vs 原圖 v76 3.7 / v81 9.2 / **v82 3.9**。
- 綁定/曲線/時窗 = v81(cfg_final.json 只改 layers)。
- 全閘(`audit_434/fullgate.sh`,REF=v81):**379 項 0 回歸**、AC1m 4/4、setup 0。
- quick AC5t_r:.108/.086/.069/.049(= v81)。
- 健檢:`Q=/tmp/q82 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v82 bash tools/mesh_gen/s4_data/chunk60/rig_v82/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v82/layers_final v82`
