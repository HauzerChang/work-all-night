# S4 rig_v32:AC12s 全對普查 → 異件碎塊歸位(AC12g)(chunk369)

## 結論
1. **全對普查**(`tools/mesh_gen/s4_speck_census.py`):用 setup 逐件渲染,對每個 (下層 S, 上層 O) 算 HH(S 的 <60px 封閉孔且 setup 全被上層蓋 = 互補針孔)與 ISL(O 的 <60px 小島坐在 S 足跡)。v30 (sleeve_left,hair_main) 123/167 與 chunk368 層級閘逐值相同 → 校準通過。
2. 直接加總 ISL 會**重複計數**(同一小島落在多層足跡上)→ 改為「足跡覆蓋 ≥50% 的最上層下件」歸屬。
3. **顏色判別 foreign**:小島原圖 Lab 與 S 外環(11px)均值 ΔE `dS` < 0.8 × 與 O 本體(31px 窗)ΔE `dO`(或 O 本體附近不存在)= 切錯件碎塊。正對照召回 106/123 px(86%)。margin 0.8 排掉模稜例(hair_front_left 頸部 35px:dS 56 / dO 59)。
4. **修法**(`tools/mesh_gen/s4_foreign_island.py`):搬進 S,以 **O over S** 合成保 rgb/α(直接 α=255 會讓半透明小島 setup 變不透明);**迭代到不動點**(上下兩件在同位置都有碎塊時,下件搬走後上件要改歸更下層 —— 單趟留 21px)。
5. **hair_main 遠端雜點是 AC6v2 的支柱**:hair_main 有 3 個 1–2px 雜點距本體 22–130px(最遠 y=493),搬走後 hair_main mesh 末梢取樣改變 → AC6v2 ratio 1.41→1.18、HT lag 0.032→0.021 ❌;加大 hr_tip 角幅反而更差(末梢帶頂點不由 hr_tip 主導)。chunk368 也遇到同型(碎塊撐 lag)。= **hair_main AC6v2 過關值部分建立在雜點頂點上**,待專門處理(先 `--skip hair_main`)。
6. leg_left HH 89 是**渲染層級**1px 針孔(layer α 無洞),不能在 layers 修;動態增量 ≈10px,視覺價值低。
7. 渲染「椒鹽」計數(`s4_salt_speck.py`,中值濾波 ΔE)在 41px 視窗基線 ~600px 紋理噪音下差異僅 1–2%,**鑑別力不足**,不當閘;獨立證據改用目視對照圖。

## 數字(v31 → v32)
AC12g 149 → 1 px;setup 差 75px(全在 v31 渲染 α≈200 的 mesh 覆蓋不足處);其他閘四動畫不變。
非 manifest 下件(rest_torso/rest_head)剩 47px 只報告:要改 rest_fg 圖才能修。
