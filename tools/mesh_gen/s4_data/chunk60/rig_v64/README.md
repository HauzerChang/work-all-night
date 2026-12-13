# rig_v64(chunk408)— 烤進 tails 緣帶的遮擋物髮絲 HF 重注入

綁定 / 曲線 / 時窗 = rig_v63;layers = v63 + tails_mass 522px(只 setup 被蓋像素;setup 合成 0px 差)。重現:`bash rig_v64/build.sh`。

## 為什麼
chunk407 剩下的 Idle AC5t_r flag 裡,~39 個 tile 幾乎全是原圖像素,原本以為是「天然粉毛」。7× 放大看,其實是原圖的淡紫髮絲
斜穿粉毛 + 髮絲間暗底被烤進 tails 圖層(髮擺開後變幽靈髮絲)。同色 / 緣帶分層參照 = 負結果(見 `knowledge/s4-ac5t-rim-stratify-negative.md`)。

## 方法
1. `quick_ac5t.sh`(v63)→ 四動畫 exp.npz + ac5t_r.json。
2. `s4_flagfill_mask.py ... 0.25 bake`:補料佔比 <0.25 的 flag tile 內 = 原圖 ∩ hidden ∩ 曝光 像素(1283px)。
3. `s4_hf_inject --grow 0 --split 16 --radius 140 --ew 40 --ef-hi 1.2`:保 LP 色,髮絲細線(HF)換成同件毛紋。
4. `s4_hidden_merge --opaque 250 --setup-slots`:收 522、拒 718(setup 可見 → 不動,保 setup = 原圖)。

## 結果
| | Idle | HT | Arm | Swish |
|---|---|---|---|---|
| AC5t_r v63 | 0.107 | 0.088 | 0.075 | 0.058 |
| **AC5t_r v64** | **0.100** | **0.084** | **0.071** | **0.052** |
streak 7→0。全閘 **374 共同項 0 回歸**(`gate_table_v63_v64.json`);AC5o ✅ grp 3、AC5w 12/12、AC12v_wide 0、AC1m/AC1m_r ✅。
目視:`cmp_idle_v63_v64.png`(列 f03/f06,左 v63 右 v64)。Idle ≤0.09 仍未達:剩下的烤入髮絲大多在 setup 可見(要改 setup 才能修)。

## 重現全閘
`rig_v63/all4.sh final <rt> /tmp/w63 /tmp/none`(事後 `git checkout -- rig_v63/eval`)→ `rig_v64/all4.sh final <rt> /tmp/w64 /tmp/w63`(~45 分)→ `rig_v63/ac1m.sh` → `rig_v64/ac1m.sh … /tmp/w63/final` → cp ac1m.json → `s4_gate_table.py rig_v63/eval/final rig_v64/eval/final`。
