# S4:動作幀 wrong-top(AC1m)與「類別碼渲染」(chunk380)

## 類別碼渲染(可重用技巧)
把每件 layer 的 RGB 換成碼(R = setup 可見 V / 隱藏補料 H,G/B = 該 texel 的 setup 畫布 x/y),α 不變,用同一 cfg 重建、PER_SLOT 渲染。
任何動作幀的任一像素都能回答:「這是哪件的哪種像素、來自 setup 哪裡」。雙線性下座標碼平滑(量化 ~1.8/3.5px)。
工具:`tools/mesh_gen/s4_motion_wrongtop.py make-code` + `rig_v42/ac1m.sh`。注意 `cp -r` 到既有目錄會巢狀 → 先 rm。

## 結論:動作幀 wrong-top 不是獨立缺陷類
- setup 時 L 可見處,T 不在其上 → 動作中 T 的 H 蓋到 L 的 V,厚度 ≤ T/L 相對位移(剛體)。量測 v41:thick 5.5 ≤ rel 7.2。
- setup 本身錯(v40 head 補料蓋領結)在碼裡被編成 V → AC1m 結構性抓不到;那是 AC1b(對原圖)的職責。
- ⇒ **AC1b 是完整的 wrong-top 閘;AC1m 只當報告/自洽檢查(setup 應 0)。**

## 用類別碼量「曝光補料」的副產發現
boot_right H 區每幀露出 1.5–1.7k px,含 1625px 純黑塊(AC7 `--natural boot_*` 豁免,天然黑件的補料黑塊沒人管)。
判準:H 區純黑連通塊 > V 區最大天然黑塊 → 補料殘黑。`s4_hidden_flat_fix.py` 只改 H(setup 逐位元不變)。
門檻教訓:×1.5 V 最大黑(547)漏掉實際露出成缺口的 147px 塊 → 改用 100px;曝光黑最大塊 98→12、0 閘回歸。
