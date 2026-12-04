# S4 rig_v17:rest_head 下緣零骨鏈 + 「上層切邊要跟下層同一權重場」(chunk 354, 2026-12-04)

承 `s4-rig-v16-hair-front-mesh.md` §4(三層交會守恆)。

## 1. rest_head/rest_torso y=188 硬切
- rest_head 是 `split_with_head` 產物,但 build 後就是普通 region slot → **直接用 chain(零骨鏈 + anchor2)轉 mesh**,不需改 split 程式。
- anchor2 chest 水平線 (330,188)-(380,188):s40 → slip 0.06 但 AC8 1.63 ❌;**s55** → 0.03、AC8 1.38 ✅(rest_head 右條長髮約 30×85px,帶寬 ≈ 2/3 條高)。

## 2. 修下層會讓上層的錯位「換方向」
- rest_head 下緣改綁 chest 後,hair_front_right 右緣 x=351(原本全綁 head)對 rest_head 的 slip 不降(4.4→4.5)—— 錯位從「hfr 跟 head、rest_head 跟 head 但 rest_torso 跟 chest」變成「hfr 跟 head、rest_head 跟 chest」。
- **規則:上層件切邊的權重場要複製下層件在同一像素的權重場**。做法:在上層 chain 再加一條與下層**同線同 s_scale** 的 anchor2(hfr 加 chest (348,188)-(380,188) s55)→ hfr/rest_head 4.5→0.66、hfr/rest_torso 5.9→2.3。
- 加錨會吃掉擺幅:同時把舊下緣斜線 strength 0.5→0.3,右髮尖 x 擺幅 11.4→11.0(≈ v16 的 97%)。

## 3. 耳墜層之上的左緣 x=326
- 加 chest 場後 hfr/earrings 4.0→5.8(退步;(326,188) 離新 chest 線 22px)。earrings 骨 = head 子骨 + Head_Tilt ±8° 擺 → hfr 左緣 x=326 綁 earrings:
  - s30 strength 1 線到 y190:earrings 0.30 但 hfr/rest_torso 6.3、AC8 1.72 ❌(三層角落 (326–331,188) 再現守恆)。
  - 線縮到 y150–182 避開角落:s25 st1 → 和 4.41 但 AC8 1.66 ❌;**s25 st0.85 → AC8 1.54 ✅、和 5.12**(final)。
  - 帶寬加大(s32/s40)反而讓 hfr/rest_head 回升(耳墜場擴到右緣)。

## 4. 結果(四對 Σ = rest_head/rest_torso + hfr/rest_head + hfr/rest_torso + hfr/earrings)
| 動畫 | v16 Σ | v17 Σ | AC11c n_fail |
|---|---|---|---|
| Idle | 6.59 | 1.95 | 23→20 |
| Tail_Swish | 5.97 | 1.96 | 23→20 |
| Head_Tilt | 25.89 | **5.12** | 25→23 |
| Arm_Sway | 6.68 | 2.00 | 23→20 |
其他閘四動畫與 v16 完全相同(AC1_setup、AC3s_c、AC9r、AC5h、AC5h_hr、AC10f、AC11v、AC11h、AC12d、全件 AC8);新 mesh AC8 rest_head ≤1.38、hfr ≤1.54,fold 0。
- 目視:右側長髮 y≈188 台階消失;殘留一條淡 1px 水平線(rest_head 下緣反鋸齒疊在 rest_torso 上,非錯位)。
- 既有未解(非本輪退步):Arm_Sway AC12d sleeve_left max 171 ❌(v16 起即如此 = 袖層左上整塊尾巴毛問題)。
