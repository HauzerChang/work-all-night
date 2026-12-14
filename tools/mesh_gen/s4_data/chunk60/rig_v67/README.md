# rig_v67(chunk412)— census foreign「緣帶」塊改色(保 α)

綁定 / 曲線 / 時窗 = rig_v66;layers = v66 + 2 個 census foreign 緣帶塊以 `s4_island_recolor.py --mask-npz` 改色(α 逐位元不變):
- leg_left 緣條 `[187,483,8,55]` 65px、boot_left 緣點 `[238,631,8,68]` 30px
- skirt `[235,360]`、tails_mass `[221,453]`、leg_right `[255,495]` 同批 tag,但有樣本比 <0.5 → 自動 SKIP
重現:`bash rig_v67/build.sh`(已驗證逐位元同)。

| | v66 | **v67** |
|---|---|---|
| leg_left 緣條曝光 ΔE vs 底下合成(all / Arm / Swish) | 34.3 / 29.0 / 45.9 | **16.2 / 12.3 / 25.8** |
| boot_left 緣點 ΔE all | 16.3 | **10.9** |
| census foreign / ghost | 796 / 239 | **723 / 239** |
| AC5t_r(I/HT/A/S) | .093/.077/.064/.045 | 同 |
| 動畫破洞 / setup 合成差 | — | 0 / 0px(α 不變、島 setup 被前件蓋住) |
全閘 **374 共同項 0 回歸**(`gate_table_v66_v67.json`);AC1m/AC1m_r ✅;AC3d worst_inc 0。目視 `audit_412/cmp_*_edge_recolor.png`(左 v66、中 v67、右 tag 定位)。

全閘重現:`rig_v66/all4.sh final <rt> /tmp/w66 /tmp/none`(事後 `git checkout -- rig_v66/eval`)→ `rig_v67/all4.sh final <rt> /tmp/w67 /tmp/w66` → `rig_v66/ac1m.sh rig_v66/cfg_final.json /tmp/w66/final <rt>` → `rig_v67/ac1m.sh rig_v67/cfg_final.json /tmp/w67/final <rt> /tmp/w66/final` → cp ac1m.json → `s4_gate_table.py rig_v66/eval/final rig_v67/eval/final`(~35 分)。
