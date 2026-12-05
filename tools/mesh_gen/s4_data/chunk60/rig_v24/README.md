# rig_v24(chunk 361)— hand_left 框裁藍灰底改歸 tails_mass

基底 rig_v23。重現:`bash tools/mesh_gen/s4_data/chunk60/rig_v24/build.sh`(需 rig_v23/layers_final)。
四動畫全閘:`bash tools/mesh_gen/s4_data/chunk60/rig_v24/all4.sh final <spine-webgl.js> /tmp/w24 /tmp/w23`(REF = 先以 rig_v23/run.sh 跑 final 到 /tmp/w23/final/<anim>)。

| 改動 | 工具 | 效果 |
|---|---|---|
| hand_left 框裁內藍灰底(手背右側 x 166–176、指縫、左緣)依 **Lab b*<−2 且 a*<14** 改歸 tails_mass(RGB=原圖);ROI y≥486(避開袖口);ROI 內剩餘 <40px 孤立塊一併改歸 | `s4_color_reassign.py --rule cool --islands 40` | 手不再拖著 x=176 直切的長方底塊;AC11c hand_left\|tails_mass 39→20 px(Arm slip 43.2→39.1) |
| tails 舊隱藏補圖(淡色)貼著搬入原圖暗底的 4px 環 Telea 重補 | `--to-blend 4` | 消除原圖暗底 vs 淡補圖接縫(r2 AC5h line 0.0039 ❌ → 0.0009) |

## 四動畫 final(REF = v23 final)
| 動畫 | AC11c n_fail(hand_left 對 px / slip) | AC5h line / thr | AC12d sl / hl | AC13f max | AC9c | 其他 |
|---|---|---|---|---|---|---|
| Idle | 13(20 / 9.9;v23 39) | 0.0012 / ✅ | 0 / 0 | 11 | ✅ 0 | AC3s_c/AC8/AC9r/AC10f/AC11v/AC5h_hr ✅ |
| Head_Tilt | 15(20 / 10.2) | 0.0011 ✅ | 0 / 0 | 10 | ✅ 0 | 同上 |
| Arm_Sway | 13(20 / 39.1;v23 39 / 43.2) | 0.0009 ✅(v23 0.0014) | 1 / 15 | 14 | ✅ | 同上 |
| Tail_Swish | 13(20 / 41.5) | 0.0010 ✅ | 0 / 0 | 16 | ✅ | AC3s_c 20(同 v23) |
setup:與 v23 差 >8 只 1 px(改歸處 setup 本來就由 hand 顯示原圖,外觀不變)。

## 輪次
- r1 `--rule ref` 窄 ROI 160–178:ROI 左緣 x=159 成新直切、紅褐手輪廓搬進 tails(AC5h line 0.0206/fgn 0.0163 ❌)→ 棄。
- r2 `--rule cool` ROI y≥476 + islands:手形乾淨,AC11c 對 39→20;AC5h line 0.0039 ❌(暗底 vs 淡補圖接縫)。
- r3 + `--to-blend 4`(掃 2/3/4/5/7:0.0022/0.0019/0.0010/0.0010/0.0010,Er 隨寬度降 → 取 4):四動畫全過,但 AC12d sleeve_left Arm 1→38(門檻 40)——袖口下手底被搬走,co-move 排除失效。
- r4 ROI 改 y≥486:AC12d sl 回 1、hand_left 對仍 20px → **final**。
- 剩餘 20px(x=177,y 491–510)= 手背真輪廓(x176→177 L 117→66,b* +0→−2;外側底 L 60–75):census 預設 straight 模式只看直線度;`--mode both`(直線 ∧ 色連續)下 v23 26→v24 9 px —— 多數為天然直輪廓,閘預設不改。

圖:`eval/cmp_hand_v23_v24_arm_f19.png`(Arm_Sway f19:左 v23 手拖底塊、右 v24)。
