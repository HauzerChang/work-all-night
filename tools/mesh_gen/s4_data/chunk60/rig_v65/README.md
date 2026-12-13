# rig_v65(chunk409)— 烤入遮擋物全件普查 + foreign/ghost 補色

綁定 / 曲線 / 時窗 = rig_v64;layers = v64 + 14 件曝光 H 的「原圖 = 遮擋物色」像素以本件 TELEA 補色(兩輪)− AC5s 衝突處還原 53px。
只動 setup 被 α≥250 前件蓋住的像素 → setup 合成 0px 差(max 0.44)。重現:`bash rig_v65/build.sh`(已驗證逐位元同)。

## 普查(`s4_bake_census.py`,四動畫曝光聯集,--opaque 250)
| | baked | foreign | ghost | 曝光加權 ghost |
|---|---|---|---|---|
| v64 | 16153 | 1305 | 654 | 12146 |
| **v65** | **14939** | **771** | **246** | **3426** |
foreign 偵測校準(`foreign_calib.json`):負對照誤報 0.3–1.5%;異材質遮擋召回 0.6–0.96,同材質(靴疊靴 0.035、紗袖疊尾 0.094)近盲 → 下界。

## 閘
| | Idle | HT | Arm | Swish |
|---|---|---|---|---|
| AC5t_r v64 | 0.100 | 0.084 | 0.071 | 0.052 |
| **AC5t_r v65** | **0.093** | **0.077** | **0.064** | **0.045** |
全閘 **374 共同項 0 回歸**(`gate_table_v64_v65.json`);AC5s n_flag_abs 32→31;AC1m ✅。
r4 原版 AC5s ❌(`ac5s_r4_fail.json`:hair_front_right 細條 hf 降)→ worse blob 內還原。目視 `cmp_fix_v64_v65.png`(左 v64、中 v65 r4、右 綠 = 目標)。

## 重現全閘
`rig_v64/all4.sh final <rt> /tmp/w64 /tmp/none`(事後 `git checkout -- rig_v64/eval`)→ `rig_v65/all4.sh final <rt> /tmp/w65 /tmp/w64`(~45 分)→ `rig_v65/ac1m.sh rig_v65/cfg_final.json /tmp/w65/final <rt> /tmp/w64/final` → cp ac1m.json → `s4_gate_table.py rig_v64/eval/final rig_v65/eval/final`。
⚠️ 同一 work dir 不可同時跑兩份 all4/build(本 chunk 踩過:殘留行程寫入同目錄 → npz 壞檔)。
