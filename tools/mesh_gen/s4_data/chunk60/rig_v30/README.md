# rig_v30(chunk367)— 頸肩「被帶出的隱藏暗」閘 AC12n + hfl 肩上暗楔修正

基底 `rig_v29/cfg_final.json`(綁定不變),只換 layers:`rig_v25/layers_final` → `rig_v30/layers_final`(`build.sh` 重產位元相同)。

## 新閘 AC12n(`tools/mesh_gen/s4_neck_dark.py`,包 `s4_dark_carry.py --chroma 255 --open 2 --qvis 1 --roi`)
旗標 = 件為最上層 ∧ final Y<70 ∧ setup 同位置 Y≥110 ∧ 非 co-move ∧ **反推本件 setup 位置 q 時本件在 q 不可見**
(可見 = 本件 α≥200 且(合成≈本件 RGB 或 上層「異色」件 max α<250))。ROI 頸肩 225,170,365,245;9 件逐幀加總;門檻 4。
- 正對照:v29 Head_Tilt f21 hfl 肩上暗楔(目視明確)→ 12;四動畫 6/12/6/6 ❌。
- 負對照(目視判天然,閘須不計):tag_pendant 左緣暗紅布(rest_torso x341–347,ROI 排除);下巴軟邊下紅鍊(head α178–243 半蓋 → 可見);
  choker≡rest_torso 共用像素(同色上層不算遮);右頸緣 hfr 頸後髮被頸緣移開露出(物理合理,AA 混色不屬單件 → 不計)。
- ⚠️ 校準是在 r1 修完後才把三條負對照規則加上去的(先修後調閘)→ 正對照 v29 仍 12 是在最終規則下重跑確認。

## 輪次
| 輪 | 內容 | AC12n I/HT/A/S | AC9c HT 新孔 | 楔核心 L(HT f00,f20–23) | 其他閘 | 結果 |
|---|---|---|---|---|---|---|
| v29 | REF | 6/12/6/6 | — | 95.5 | — | — |
| r1 | hfl 底墊抄 head(上層)色 `--mode above` | 0/0/0/0 | 0 | 137.6 | 同 v29 | 楔變淡,仍偏暗(head 頸影色) |
| r2 | hfl+choker 底墊清 α(`s4_pad_clear.py`) | 0/0/0/0 | 5 px (271,195) | — | 同 | 棄:底墊兼縫背襯 → 開洞 |
| r3 | hfl 抄 sleeve_left(下層,skip choker)+ choker 抄 sleeve_left,α 不變 | 0/0/0/0 | 0 | 137.6 | 同(AC13f Idle mean 3.3→3.5) | **final** |
| r4 | r3 + hfl 清 α(dilate 3) | 0/0/0/0 | 3 px (271,196) | 166.3 | 同 | 棄:針孔 |
| r5 | r3 + hfl 只清 q 聯集(dilate 1) | 0/0/0/0 | 3 px (271,196) | 166.3 | 同 | 棄:q 像素本身就是 f05 縫背襯 |

final:AC12n 四動畫 0;AC11c(nat) 0/0/0/0、AC9c(REF v29)0、setup 與 v29 像素差 0、錨稽核 24/0;其他閘與 v29 逐行相同(AC13f Idle mean 3.3→3.5)。
⚠️ 殘留:r3 楔處仍是 4–5px 略暗的肩膚色塊(L≈138 vs 周圍肩 ≈180;來源 q 是鎖骨陰影色),只有 Head_Tilt 極端幀;r4 能到 166 但開 3px 洞(洞比淡塊糟)。
下一步可試:清 α 但保留「f05 洞像素反推回 hfl 的材料點」(per-pixel 背襯保留),或 `--mode front --target-y` 把色往肩亮色拉。

目視:`eval/cmp_shoulder_v29_r3_r5_Head_Tilt_green.png`(綠底,上 v29 / 中 r3 / 下 r5;f00/f05/f21)、`eval/v29_neck_spots_HT.png`(v29 三處候選)。

一鍵:`bash tools/mesh_gen/s4_data/chunk60/rig_v29/all4.sh final <rt> /tmp/w29 /tmp/w28`(REF;需先 v28)→ `bash tools/mesh_gen/s4_data/chunk60/rig_v30/all4.sh final <rt> /tmp/w30 /tmp/w29`(需 `NODE_PATH=$(npm root -g)`)。
