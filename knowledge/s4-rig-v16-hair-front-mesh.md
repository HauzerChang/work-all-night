# S4 rig_v16:前髮 region 直切轉 mesh + 漏切普查負結果 (chunk 353, 2026-12-04)

承 `s4-rig-v15-hand-right-claim.md`、`s4-rig-v12-cut-census.md` §3。

## 1. 漏切普查(`s4_claim_census.py`)
- `s4_grabcut_claim.py --dry` 對全件跑 → claim 扣「任一前件 α≥128」= rest-only 候選。
- 結果:hand_left 14 / sleeve_left 24 / tag_pendant 9 / earrings 3(負對照 hand_right 修後 33)→ 無漏切。
- 大量 claim 都是 **GrabCut 吞同色鄰物**(fox_ears 吞頭頂髮 1061、hair_* 吞後髮、belt/skirt 吞袍):GrabCut 不知道「別的件」,只能當候選、須目視;對同色件(髮/毛/袍)不可直接認領。

## 2. 零骨鏈(region → weighted mesh 只為了切邊)
- `chains` 項 `bones: [], levels: [], rot: [], phase: []` → 全頂點 100% 綁 anchor_bone(= 原 slot 骨,動畫不變),只靠 `anchor2` 在切邊漸變綁鄰層的骨。不需要改 build 程式。
- 切邊在哪一層之上就綁該層的骨:x=351 上段下面是 rest_head(head)、下緣斜切下面是 rest_torso(chest)。

## 3. 結果(Σ hair_front 切線 slip,四動畫)
| 動畫 | v15 | v16 | 最大對 v15→v16 |
|---|---|---|---|
| Idle | 15.3 | 5.2 | fr/rest_torso 4.6→1.2 |
| Tail_Swish | 15.1 | 5.1 | fl/hair_main 4.2→<0.5 |
| Head_Tilt | 36.1 | 17.1 | fr/rest_torso 13.5→5.9、fl/hair_main 9.0→1.4 |
| Arm_Sway | 15.2 | 5.3 | fr/rest_torso 4.6→1.3 |
AC11c n_fail 25/24/25/24 → 23/23/25/23。其他閘(AC3s_c、AC9r、AC5h、AC5h_hr、AC10f、AC11v、AC12d、AC8 既有件)四動畫同 v15;新 mesh AC8 shear ≤1.33 ✅、fold 0。

## 4. 取捨與教訓
- **帶寬 vs 剪切**:前髮件只有 ~50px 寬,s_scale 20 → AC8 shear 3.3 ❌;s50 才過(帶寬 ≈ 件寬,等於整片漸變)。
- **黏邊 vs 擺幅**:下緣全強度綁 chest 時右髮尖水平擺幅 19.9→3.6px(18%)—— 髮尖等於被釘在胸口。strength 0.5 → slip 5.9、擺幅 11.8(59%),三對 slip 和最低(14.4 vs 全強度 16.6)。
- **三層交會守恆再現**:(351,188) 正好是 rest_head/rest_torso 自身的水平切線(Head_Tilt 11.5px,既有),連續 mesh 必對其中一層滑 → hair_fr/rest_head 4.4 是下限附近。根治仍是 rest_head/rest_torso 交界轉 mesh(同 rest_torso 轉 weighted mesh 課題)。
- earrings 對 3.2→4.0(Head_Tilt):耳墜本來就在髮下擺動,屬天然遮擋相對運動,不算退步。
