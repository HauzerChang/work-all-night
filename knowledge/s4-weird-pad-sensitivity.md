# S4:AC5w ring pad 敏感度 + 平塊補料(chunk384,rig_v46)

1. **校準正對照要能區分被調參數**:AC5w `--calib` 的正對照 = 全域離色域色 → pad 32–96 全 16/16,對 pad 無鑑別力。
   改「錯位移植」正對照(本件自己的色,但附近沒有)才看得出 pad 越大召回越低。
2. **「附近」的定義要以真資料為準**:near=60px 定義下 pad 32 最好,但真資料 pad 32 的 88px 旗標是正常中灰毛束(最近同色 V 76px)
   → 合理色可能 60–90px 外才有同色。strict near=120:pad 32/40/48 全召回、64 掉 → **pad 48 在平台內**;pad 40 為敏感度帶邊緣。
3. **pad 40 抓到的是紋理問題不是色問題**:(244,352) 為 patch_fill 遺留的平坦方斑(灰褐、無毛紋)。AC5t(16px tile 比例)有 flag 該 tile 但被全件比例稀釋。
   像素級「低高頻能量」連通塊對 tails_mass 無鑑別力(可見區天然平塊 522px > 曝光區最大 330px)。
4. **修法**:平塊用 exemplar(`s4_patch_fill --target_mask` patch13 + EM4)不用 TELEA(TELEA 會再生平塊,chunk383 r3 教訓);
   `s4_hidden_merge --opaque 250` 保證 setup 逐位元同。四動畫 218 項閘 0 回歸;AC5w p40 64→25、p48 Σw 1895→1474。
5. **流程雷**:`rig_vN/all4.sh` 會寫 `rig_vN/eval/<tag>`;以無 REF 重跑舊版 final 會覆寫 committed REF 版 eval → 閘表誤判(本輪 AC9c ×4「improve」即此假象)。重跑舊版後 `git checkout -- rig_vN/eval`。
