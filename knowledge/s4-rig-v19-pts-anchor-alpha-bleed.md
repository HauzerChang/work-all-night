# S4 rig_v19:硬切邊點集錨 + atlas 擴色消「動起來才出現的切邊暗線」(chunk 356, 2026-12-05)

承 `s4-rig-v17-rest-head-mesh.md`(上層切邊複製下層權重場)、`s4-rig-v18-ac12d-comove.md`。

## 1. anchor2 點集化(`pts`)
- 框裁切邊不是單一直線(下巴 y=215 橫切 + hair_main x=261 縱切 + 耳墜 x=318),手寫 line 每條都要調。
- `s4_cut_census.py --edges-out` 直接輸出每層對「連續(=人工硬切)邊」像素 → 當 anchor2 的 `pts`,d2 = 離最近邊點距離 / s_scale。
- 規則:**下層件在上層件框裁邊附近綁上層骨**(rest_torso/earrings/hair_main 綁 head),把框裁邊兩側變成同一權重場。
  下層是 region 時直接轉零骨鏈 mesh(rest_torso grid 8、earrings grid 6),其餘權重 = 原骨,setup 不變。
- **anchor2 順序 = 優先序**:後套用者在近處覆蓋。chest(縱切遠段)先、head(下巴角落)後 → 角落 (261,215) 跟頭、往下漸變 chest。
- 擴大一個錨的 s_scale 會伸進別的切邊:chest pts s160 讓 hair_main 在 hfl 左緣 (232,199) 變 ~70% chest → hfl/hair_main 1.43→4.25。
  修法:在該切邊再加一條 head pts(s30)。**每改一個錨要看全部層對 diff,不只目標對**。
- 結果 Head_Tilt 頭部五對 Σ 17.0→2.31;四動畫 AC11c n_fail 19/19/22/20 → 15/15/18/16;hair AC8 ≤1.567;hair tip_amp −0.5%(Head_Tilt)~ −3%。

## 2. 切邊暗線 = straight-alpha 雙線性取樣混進 atlas 黑 texel(不是錯位、不是缺底墊)
- 現象:v17 起記的「y=188 殘留 1px 淡線」、下巴 y=215 線、rest_sleeve_r 左上 L 形線 —— setup 看不到,動起來才出現。
- 排除:下層底墊完整(hair_main 在 head 下 α=255);canvas α 掉到 ~194 是非分離混合寫 dest α(α_s²+α_d(1−α_s)),不影響遊戲畫面。
- 真因:**RGB 變暗到鄰點 ~72%**。atlas α=0 texel 的 RGB ≈ 黑(環帶平均 45/39/52);非 PMA 貼圖雙線性在次像素位移時把黑 RGB 混進邊緣 texel,再乘 α → 暗線。
  setup 1:1 對齊取 texel 中心 → 看不到;這也是 Cocos「Premultiplied Alpha 關閉」時會出現的同一問題。
- 真值:**PMA 渲染**(premultiplied 貼圖 + PMA 混合,在 premultiplied 空間濾波 = 數學正確)。r12 縫像素 107 vs PMA 140;擴色後 140 = PMA。
- 修法 `alpha_bleed`:atlas 每 region 的 α=0 texel 由不透明鄰點擴色 4 圈;**內容貼齊 rect 邊的框裁件要再擴到 2px 打包間隙**(r13 漏 → rest_sleeve_r L 角仍 153 px)。
  只改 α=0 texel → setup max diff 5、>8 px 0。
- 新閘 AC13f(`s4_edge_fringe.py`):非 PMA 幀 vs PMA 幀,內部(ref α≥250)變暗 >12 的像素數。負對照 ref vs ref = 0;正對照 v18 660–684/幀 → v19 14–17 ✅。
- 通則:**評估「切邊/縫」視覺時要有渲染真值對照**;只看 setup 或只看 α 會把取樣問題誤判成錯位/缺圖。對 Cocos 交付:atlas 一律擴色(或開 PMA 並 premultiply 貼圖)。
