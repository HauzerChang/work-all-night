# S4 rig_v11:x=330 垂直切線 — 幾何精確滑移閘 AC11v + rest_sleeve_r 左緣第二錨 (chunk 348, 2026-12-03)

承 `s4-rig-v10-force-dedup-hcut.md`。bridge 第三輪仍未回。

## 1. 問題
`split_rest_v2`:rest_torso(region,綁 chest)保留 x ≤ 346、rest_sleeve_r(綁 arm_r,畫在上層)從 x > 330 起。
吊牌左側紅袍的「可見」邊界 = rest_sleeve_r 左緣 x=330;手臂一轉,右側紅袍跟手臂走、左側跟胸 → 垂直錯位線。

## 2. AC11v `s4_vcut_slip.py`(幾何精確)
- 影像版(per-slot 渲染 + phaseCorrelate,32px 窗)**棄**:剛體層對照(同層兩窗)就有 1.67px 雜訊,與待測量級相同。
- 幾何版:從 spine json 重建 setup 世界座標(region = bone+x,y ± w/2,h/2;weighted mesh = bone world + bind,setup 骨無旋轉),
  每幀用 `s4_rig_vertex_dump.js` 世界頂點插值(region 雙線性、mesh setup 三角重心),slip = |D_sleeve − D_torso|。
  重建檢查:層位移 ≤ 4.2px(數 px 級 = 重建正確)。門檻 0.5px;只量可見邊 x=330/331。
- 正對照 rig_v10:Arm_Sway **5.54px**、Idle/Swish/Head_Tilt **2.96**(y 越下越大,y≈450 最大,y≥490 被 AC11h 的 tails_r 錨壓下)。

## 3. 修法:第二錨(`anchor2`)
`s4_rig_build_v2.py` chain 新欄位 `anchor2: [{bone, line, s_scale, strength}]`:f2 = 1 − smoothstep(d/s_scale),
權重 W ← (1−f2)·W + f2·e_bone。rest_sleeve_r:`{bone: chest, line: [[330,225],[330,520]]}`。
| 輪 | s_scale | AC11v Arm_Sway | rest_sleeve_r shear p99 | 手臂區(x 370–400)擺幅保留 |
|---|---|---|---|---|
| v10 | — | 5.54 ❌ | 1.098 | 3.24(100%)|
| b1 | 40 | 0.050 | 1.234 | 3.24 |
| **b2** | **60** | **0.045** | **1.151** | 3.16(98%)|
| b3 | 24 | 0.056 | 1.320 | 3.24 |
| b4 | 90 | 0.049 | 1.101 | 2.83(87%)|
選 b2:shear 與 v10 相近、手臂幾乎不受影響。過渡帶越窄剪切越大(b3),越寬吃掉手臂動作(b4)。

## 4. 回歸(b2 vs v10)
四動畫 AC11v 全 ≤0.048;AC3s_c 1/17/1/2、AC9r 269/215/278/286、AC8 其他件位元相同;AC10t Arm_Sway 0;
AC11h −0.15/−0.37/−0.66 → 0.30/−0.13/−0.28(仍 ✅)。setup 109px 差、最大 5/255(bind 座標四捨五入,非可見變化)。

## 教訓
1. **雙層硬切的滑移用幾何量,不用影像配準**:兩層的變形已知(頂點 dump),影像 phaseCorrelate 的雜訊和訊號同量級。
2. **切線兩條就要兩個錨**:LBS 權重漸變可疊加(下緣 tails_r + 左緣 chest),各自 smoothstep 帶寬按「剪切 vs 保留動作」取捨。
