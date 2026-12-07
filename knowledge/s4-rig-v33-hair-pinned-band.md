# S4 rig_v33:hair_main AC6v2 的「釘住頂點」稀釋 → 評估器排除 anchor2 頂點 (chunk 370, 2026-12-07)

承 `s4-rig-v32-foreign-island.md`。chunk369 發現搬走 hair_main 3 個遠端 1–2px 雜點 AC6v2 就 ❌(ratio 1.41→1.18)。

## 結論
- **不是動畫壞,是量法把兩片不同性質的頂點混在末梢帶**:hair_main = 左側自由擺長髮(hr_tip)+ 軀幹前垂髮(anchor2 錨 chest,防接縫)。
  `--axis y` 末梢帶(最低 20%)一半是 chest 頂點 → 末梢角幅稀釋。雜點把 region 撐高,多出純 hr_tip 格子 → v32 的「過」是假象。
- 加大鏈角幅(chunk369 r3)反而更差:因為根/末梢兩帶都混了不同骨。
- 修評估器:`s4_rig_cloth_metric_v2.py --spine jiuwei.json --pin-bones chest [--pin-w 0.5]` 排除被釘骨權重 > 0.5 的頂點再分帶。
- 校準:正(v32、誠實 layers)4/4 ✅;負「tip rot 0」「鏈 phase = head phase」4/4 ❌。
- **lag 的語意**:hair 根帶以 head 為主,所以 lag 量的是「頭→髮」跟隨延遲,不是 mid→tip 鏈內間距(mid=tip 同相仍過是對的)。
  要量鏈內間距需根帶也排除 head 主導頂點(未做,目前無需求)。
- 一般教訓:**多錨件(anchor2)做布料指標時,必須先排除被釘頂點**;否則指標會被「錨片大小 / 邊角雜點」左右。sleeve_left 也有 chest 錨(肩頸),目前量法照舊、值 2.32–5.6 有餘裕,未改。
