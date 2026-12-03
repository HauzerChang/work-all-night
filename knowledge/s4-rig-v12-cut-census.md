# S4 rig_v12:硬切線普查(AC11c)+ 長髮/袖上緣/三層角落 (chunk 349, 2026-12-03)

承 `s4-rig-v11-vcut.md`。bridge 第三輪仍未回。

## 1. AC11c `s4_cut_census.py`(泛化 AC11v 到全部層對)
- 候選邊:上層 U 的不透明邊像素 p(4 鄰 q 在 U 透明)、**p setup 可見**(U 為最上層)、q 處最上層可見 = L(L 在 U 之下)、L 在 p 也不透明。
- 人工切判定:**長直線**(同法向邊像素沿切線連續 ≥ 15px,形態學 opening)。色差版(setup |ΔRGB|<40)把手蓋尾巴、袖蓋尾巴等天然遮擋當切線(手/白毛同色)→ 棄。
- slip:region 4 角雙線性、mesh 三角索引圖 + 重心(向量化,0.6 s/動畫)。AC11c:連續邊 ≥8px 且 slip>0.5 的層對數。
- 校準:v10 正對照 rest_sleeve_r/rest_torso 5.558(與 AC11v 5.54 吻合);v11 該對降為 1.35(上緣 y=218)。
- **普查揭露 v11 隱性退步**:anchor2 chest 線一路畫到 y=520 → 角落 rest_sleeve_r vs rest_tails_r 0.011→3.227(AC11h 影像閘沒抓到)。

## 2. 修正(Arm_Sway 為主,四動畫回歸)
| 切線 | v11 | final | 法 |
|---|---|---|---|
| hair_main/rest_torso x=261(Head_Tilt) | **29.14** | 4.47 | anchor2 chest y290–360,s120,str 0.85 |
| 同上(Idle/Swish/Arm_Sway) | 7.28/6.68/7.28 | 1.11/1.02/1.12 | |
| rest_sleeve_r 上緣 y=218 | 1.34 | 0.12(vcut 點量)| anchor2 chest 上緣線 s35 |
| rest_sleeve_r/rest_tails_r 角落 (331,520) | 3.23 | 2.11 | tails_r 線 s20 str 0.35 |
- **三層角落守恆**:rest_torso(chest)vs rest_tails_r 本身在 y=520 就 slip 3.28 → 角落袖子無論跟誰,兩對 slip 和不變(c1/c2/c3 實測:3.23+0 / 1.63+1.62 / 0+3.21)。strength 0.35 讓 AC11v ≤0.5 仍過(0.46)。根治要把 rest_torso 也轉 weighted mesh(下緣漸變到 tails_r)。
- **長髮綁胸的剪切代價**:line 從 y=260、s70、全強度 → Head_Tilt slip 3.09 但 AC8 hair shear 2.33 ❌(r_min 0.41,頭與胸間的髮被壓縮)。線頭下移到 290、帶寬 120、強度 0.85 → shear 1.53 ✅、slip 4.47。

## 3. 普查順帶發現(未修,排下一步)
- **左手大擺時手下曝光區塊狀灰白**(Arm_Sway f19/f21,hand_left 擺 38px;=「手旁曝光帶 EM 偏糊」):比任何切線都顯眼。
- hair_front_left/hair_main x=232、hair_front_right/rest_head x=351、skirt/rest_torso x=326:region 件的框裁直切(region 不能 anchor2 → 需轉 mesh)。
- 切線一滑就出 α<255 的細縫(f01 x=229 α 217):直切 + 雙層反鋸齒的 conflation。

## 教訓
1. **閘要普查,不只盯一條線**:單線閘(AC11v)會讓修法把錯位推到隔壁(角落)而不自知。
2. **硬切 = 長直線**,不是「顏色連續」:同色異物(手/白毛)讓色差判定失效。
3. **三層交會點的 slip 守恆**:只能分攤,根治要讓第三層也有權重漸變。
