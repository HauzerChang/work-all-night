# rig_v23(chunk 360)— tails 平移拷貝偏移場 + atlas 近透明 texel 擴色

基底 rig_v22。重現:`bash tools/mesh_gen/s4_data/chunk60/rig_v23/build.sh`(需 rig_v21/layers_final;σ 預設 5)。
四動畫全閘:`bash tools/mesh_gen/s4_data/chunk60/rig_v23/all4.sh final <spine-webgl.js> /tmp/w23 /tmp/w22`(REF = 先以 rig_v22/run.sh 跑 final 到 /tmp/w22)。

| 改動 | 工具 | 效果 |
|---|---|---|
| gap_absorb 下層 tails_mass 平移拷貝(x−14)後加**平滑偏移場**(邊界環差 Telea 內插 + Gauss σ5) | `s4_gap_absorb.py --lower-offset 5` | 拷貝塊亮度階(平均 19 階)消失;AC5h 細線 px Idle 7→4、Head_Tilt 11→4 |
| atlas alpha_bleed 把 **α≤8 近透明 texel** 也視為未知擴色 | cfg `alpha_bleed_known: 8`(`s4_rig_build_v2.py`) | AC13f Arm/Swish 21→14/16,四動畫 mean ≈12–14 → 5–7 |

## 四動畫 final(REF = v22 final)
| 動畫 | AC5h (line / thr) | AC13f max/mean | AC9c | AC11c n_fail | AC3s_c | AC12d sl | 其他 |
|---|---|---|---|---|---|---|---|
| Idle | ✅ 0.0016 / 0.0020(v22 ❌ 0.0028) | 11 / 5.2(v22 19/11.9) | ✅ 0 | 13 | 0 | 0 | AC1/AC5h_hr/AC8/AC10f/AC11v ✅ |
| Head_Tilt | ✅ 0.0015 / 0.0019(v22 ❌ 0.0041) | 10 / 5.5(19/12.6) | ✅ 0 | 15 | 0 | 0 | 同上 |
| Arm_Sway | ✅ 0.0014 / 0.0023 | **14** / 6.4(v22 ❌ 21) | ✅ 0 | 13 | 0 | 1 | 同上 |
| Tail_Swish | ✅ 0.0015 / 0.0033 | **16** / 6.7(v22 ❌ 21) | ✅ 0 | 13 | 20 | 0 | 同上 |
setup:48 px 與 v22 差 >8(tails 重補可見邊),該處對原圖誤差 55.2 → 30.6;整體 6.974 → 6.971。

## 試過未採用(工具選項保留,預設關)
- r3 `s4_color_reassign.py --rim 2`(hair_main 距袖 ≤2px 亮/暖邊改歸袖):各閘不變,亮輪廓 proxy 164.8→164.6 → 無效。
- r4 `s4_underlay.py --src-maxL 90`(hair_under2 Telea 源排除亮髮絲):幀差 ≤66 px、各閘不變 → 無證據不採。
- 兩者都是在追「臂緣亮輪廓」,最後證明那是**渲染 α 通道假象**(見 `eval/alpha_cover_idle_f03_whitebg.png`,`s4_rig_render.js ALPHA_COVER=1`)。

圖:`eval/cmp_tails_refill_v21_v22_v23.png`(tails x150–215,y420–500;中 = v22 拷貝塊、右 = v23 偏移場)。
