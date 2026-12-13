# S4 — 烤入遮擋物全件普查 + foreign/ghost 補色(chunk 409)

## 問題
切圖時,件在 setup 被上層(遮擋物)蓋住的隱藏區 H,若沒被補料取代,就仍是**原圖像素 = 遮擋物本身的顏色/輪廓**。
動畫擺開後露出 → 「幽靈遮擋物」(chunk408 在 tails 緣帶找到幽靈髮絲)。本 chunk 把檢查擴到所有件。

## 工具
- `tools/mesh_gen/s4_bake_census.py <layers> <animdir,...> --opaque 250 [--mask-dir D] [--json J]`
  - hidden = α≥128 ∩ **spine draw order 在本件之上**的 slot(setup 渲染 `setup_<slot>.png`)α≥opaque。
    ⚠️ 不能用 manifest z:z=0 底墊(hair_under*/pocket_under)會被當前件(r1 把 sleeve_left 曝光 H 灌到 10967,修正後 442)。
  - exposed = hidden ∩ 四動畫任一幀可見(`s4_exposed_hidden.py` count);baked = exposed ∩ max_c|layer−原圖| ≤ 20。
  - **foreign** = baked 中 Lab 色不在本件 setup 可見調色盤內(kNN 距 > 調色盤自身 leave-one-out p99)。
  - **ghost** = baked 中 ΔE(對 r=8 內本件可見均色)> 本件 V 內部(距 H 邊界 >8px)同量 p99。
    null 取切口附近 V 會被遮擋物殘邊灌高(thr 80–120 → 全盲),故只取內部。
  - fringe(距前件邊界 ≤4px)**沒有鑑別力**:小件的曝光 H 幾乎都在邊界 4px 內。
- `tools/mesh_gen/s4_bake_fix.py <layers> <mask_dir> <out> --grow g --radius r`:foreign∪ghost(在 baked 內膨脹 g)以本件其餘像素 TELEA 補色。
  目標皆 ⊂ setup 被 α≥250 前件蓋住 → **setup 合成 0px 差**(實測 max 0.44)。
- `tools/mesh_gen/s4_bake_census_calib.py`:foreign 正/負對照。

## 校準(`rig_v65/foreign_calib.json`)
- 負對照(本件可見像素對半,held-out 當測試):誤報 0.3–1.5%(earrings 4.9%)。
- 正對照(遮擋件 setup 可見像素):**異材質高**(leg_left←sash/skirt 0.90–0.96、hair_main←head 0.95、boot_left←leg_left 0.96);
  **同材質近盲**(boot_right←boot_left 0.035、tails←sleeve_left 紗袖 0.094、fox_ears←head 0.081、boot←boot)。
  → foreign 是**下界**:同材質遮擋(靴疊靴、紗袖疊尾、髮疊髮)的幽靈輪廓色票法看不到,需結構偵測(輪廓方向細線)。

## 結果(v64 → v65)
| | baked | foreign | ghost | 曝光加權 ghost |
|---|---|---|---|---|
| v64 | 16153 | 1305 | 654 | 12146 |
| r3(grow1 r5) | 15080 | 796 | 251 | 3167 |
| r4(grow2 r7) | 14888 | 742 | 226 | 2761 |
| **r5 = v65**(AC5s worse blob 還原 53px) | 14939 | 771 | 246 | 3426 |
全閘 374 共同項 0 回歸。AC5t_r(tails)Idle/HT/Arm/Swish 0.100/0.084/0.071/0.052 → **0.093/0.077/0.064/0.045**(副作用:tails 2005+1587px 補色亦降 crack flag)。

## 剩餘 / 限制
- leg_left 116px foreign(曝光加權 2957 = 全件最大):左側**孤立灰藍小島**整塊是別件(紗袖色),TELEA 只能從島本身取色 → 修不動;
  屬切圖歸屬錯誤(應交 `s4_foreign_island.py` / 重新歸屬),不是補色問題。
- boot_right 3348 baked(全是 boot_left 皮革,同材質)、tails 9464 baked(多為紗袖下透出的尾毛)—— 顏色上合理,是否有幽靈輪廓需結構閘。
- belt 12 foreign 修不動(件太小、來源像素少)。

## 與 AC5s 的衝突(r4 → r5)
TELEA 補色把髮條裡被烤進的膚色線抹平 → AC5s(細條紋理閘,v53 基線)判 hf 下降(hair_front_right 52px > 40)。
HF 重注入(hf_inject)救不回 → 在 AC5s worse blob bbox ±2px 內還原。含義:**AC5s 基線本身含烤入物**,
「去掉遮擋物細線」與「保住細條高頻」在細條件上互斥;要兩全需「同件髮絲 HF 搬移 + 保 LP」對細條專用版(未做)。
