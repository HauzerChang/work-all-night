# S4:上層隱藏補料蓋住下層可見內容(wrong-top)與 AC1b(chunk379)

## 問題
補圖時每件都把「被別件遮住的區域」補上像素(隱藏補料)。這只在**該件畫在遮擋件之下**時才真的隱藏。
若 draw order 讓它畫在上面(head 在 choker/hair 之上、sleeve_left 在 hand_left 之上、leg 在 boot 之上),補料就直接**蓋住下層的可見內容**:
v40 setup 領結整個不見(974px)、手環被袖布蓋、靴口出現膚色透鏡。

## 為何先前所有閘都沒抓到
- AC1 = 全域平均色差 ≤6:1749 px 錯色攤到全角色只有 0.63。
- 其他閘都是「動作幀相對 setup/REF」的回歸或縫/孔類,setup 本身錯了它們看不見。
- 綠底預覽上看到的是透鏡外圈細線(渲染 α 假象),內部錯色因為顏色「合理」(膚色)反而不顯眼。
→ **教訓:要有「局部、對原圖」的 setup 保真閘,全域平均會掩蓋整塊錯誤。**

## AC1b(`tools/mesh_gen/s4_setup_blob.py`)
- d = max_c|src − render|,median3,>thr(40)的連通塊 ≥min_area(40)。
- 分類用 per-slot setup 渲染:塊內 ≥30% 像素「下層 α≥250 件比最上層更像原圖 >15」→ wrong_top(可修);否則 no_under(下面沒有件,改色會被件帶走 —— 見 v39 AC12d 教訓,只報告)。
- 校準:v40 4/4 wrong_top 抓到;合成貼塊 30/30;修後 0。thr30/min20 版本另報(臉緣小塊)。

## 修法(`tools/mesh_gen/s4_wrong_top_fix.py`)
- **必須多層**:只清最上層(r1)會露出第二層的隱藏補料(head 清掉 → hair_front_right 暗補料;leg_left 清掉 → leg_right 的邊在靴上成新切縫,AC11c slip 6.8)。
- 逐像素找最像原圖的最上層不透明件 Q,清掉 Q 之上所有比 Q 差 ≥margin 的件。結果:0 閘回歸,AC1 0.63→0.12。
- 清除後動作幀不開洞:被清區下面本來就有 Q(不透明),件移動時露出的是 Q 或 Q 下的件(已由 AC3g/AC9r/AC9c 驗證 0 回歸)。

## 0<α<128 綠底細線(STATE (b))
`ALPHA_COVER=1` 渲染下消失(角色內 α<250 1350 → 148,RGB 不變)= blendFunc α 假透明,非破圖。量化時要用 cover 渲染或只看 RGB。
