# S4 (i5) 「setup 可見 718px 烤入髮絲」= 尾巴自身毛緣,不是髮絲(chunk 444)

**來源**:chunk408 反向 flagfill(`bake`)拿到「AC5t_r 旗標 tile 內、補料占比 <0.25、= 原圖」的像素,hidden_merge 收 522、
拒 718(setup 可見),之後一直當 A 類待辦「setup 可見 718px 烤入髮絲」。

**v85 重算**:bake 遮罩 777px,其中 setup 可見 752(上層覆蓋全 0,單一連通塊,canvas y284–341 × x22–71 = 尾尖上緣,髮捲下方)。

**裁定(不是缺陷,不改)**:
1. kNN(Lab,k=7)以 hair_main / tails 同窗不透明像素為類別參照,hold-out 校準:hair→hair .987、fur→hair .018。
   752px:**fur 675 / dark 71 / hair 6**(6 個全是單點,低於 fur 誤判底 ≈ .018×675 ≈ 12)→ 沒有可搬的髮絲。
2. 71 暗像素:63% 在 tails α 邊 3px 內(輪廓/抗鋸齒),其餘在毛束間 ≤7px(毛間陰影)→ 跟尾巴走才是對的。
3. 9× 目視(`audit_444/zoom_mask.png`):綠框是粉毛帶本身;紫色髮絲在框外(屬 hair_main)。

**為什麼當年會被叫成「烤入髮絲」**:bake 遮罩是「AC5t_r 旗標 tile 內的原圖像素」,只證明「AC5t_r 在這裡覺得紋理怪」,
不證明像素屬別件。chunk408 目視的是 hidden 那 522px(真的有髮絲);setup 可見那半邊被同一標籤帶過、從未分類。

**教訓**:「烤入 X」類標籤必須逐像素分類(對照件色 kNN + hold-out 校準)才可列待辦;AC5t_r 旗標只是位置線索。
reassign 到 hair_main(setup 0px 可行)在這裡反而會讓粉毛跟頭走 → 不做。
