# S4 chunk377:setup 件間透明縫(AC1g)與「最上件測地延伸」補法

## 結論
1. **暗底評估會藏縫**:SAM 切件在交界留 1–3px α<128 縫。AC1 疊 bg(40,30,36) 算 L1、縫處原圖也暗 → 看不出;iou 參考前景 = 切件聯集(本身帶縫)。**目視/指標一律另疊綠底**;AC1g = close5(setup α≥128) ∩ α<128。v38 1495 px → v39 140。
2. **延伸要給 draw order 最上件**:最下件(多為 tails_mass)延伸 → 擺動時延伸條跟尾巴走、切線 slip(AC11c/AC11r 退,與 chunk376 r3 同機制)。最上件(sash/skirt/boot/sleeve)延伸蓋在下層之上,下層擺開時露出的仍是原有縫。
3. **必須測地成長**:用歐氏距離 ≤dil 判候選,上層件會「隔空」延伸進別的縫成孤島(hair_main→skirt,AC12g 32px)。沿縫 8 連通由件本體成長即消失。
4. **顏色用原圖**:縫在 setup 完全可見 → 原圖色就是真值(L1 0);動作幀目視與 TELEA 無差。
5. **k 不能再大**:k=7(寬縫)把 >4px 的口袋也蓋掉 → AC12s/AC9r/AC3s_c 退。寬口袋另處理。
6. **AC3p 跳升先查每幀透明縫**:補縫讓「setup 天然縫」扣除消失 → AC3p core 上升;直接數每幀 close9 縫(v39 −20%、新縫 ≤8px/幀)才是真回歸判據。

## 指令
- `python tools/mesh_gen/s4_setup_gap_fill.py <L_in> <L_out> --setup <fr/setup.png> --order <slots> --assign upper --geo --color src [--dry]`
- `python tools/mesh_gen/s4_alpha_crack_census.py <L> --setup <fr/setup.png> --json o.json --mask-dir D`(件|交界件分組;可見度欄位在暗底下失準,只作分組)
