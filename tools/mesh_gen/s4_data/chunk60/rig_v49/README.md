# rig_v49(chunk387)— (n) AC5L 長直軸向軟接縫閘 + Poisson 軟邊柔化

綁定 / cfg 參數 = rig_v48;只換 layers(`build.sh` 逐位元重現 `layers_final`,已驗 REPRO_OK)。

## (n) AC5L:`s4_long_line.py`(AC5b 的第二尺度)
線像素 = σ1.5 Lab 梯度 ≥1.0、方向距軸 ≤15°、沿法向 1px 脊(容 ±1 位移、縫隙 ≤2)、沿邊連續 ≥ **32px**;離 α 邊 ≥3px。
AC5L(每件)= 曝光 H 線像素(扣除線元件 ≥25% 在 V 的「天然線延續」)≤ max(8, 3 × 同件 V 天然密度 × |H|)。
校準(`ac5l_v48_calib.json`,B48 同件他處方塊、LP ΔLab 4–12、羽化 0–3):**tails_mass 召回 0.63–0.79、天然 0**(V 59851px 內 0 線);
skirt 0.34–0.54 / 0;hair_main、sash_train 天然軸向線多(假陽性 0.6–0.8)→ 只靠密度 allowance,鑑別力弱。

| 版本 | tails_mass 線 px(run32)| 原線兩側 4–8px 均色差 中位 / p90 | run24 tails 線 | AC5L |
|---|---|---|---|---|
| v48 | 76(3 段:右上縱邊 38、中左橫邊 33、5)| 19.5 / 25.4(≈ 天然 V p90 17.3)| 241 | ❌ |
| grow 10 cut1 / cut3 | — | 13.0 / 11.9 | — | — |
| grow 24 | 0 | 8.9 / 15.3 | — | ✅(改 6501px) |
| **v49(grow 16 cut 3)** | **0** | **9.8 / 16.4** | **141** | **✅**(改 3448px) |

天然 V 隨機軸向位置兩側差 p50 7.2 / p90 17.3 / p98 25.1。

## 修補:`s4_seam_soften.py --mode poisson --grow 16 --cut 3`
`--cut`(新):接縫跨越帶半徑;軟邊的色階分佈在 4–6px 寬,cut 1(3×3,硬縫用)只切掉 1px → 改 cut 3(7×7)。只 H、`s4_hidden_merge` α≥250。

## 輪次
| 輪 | 內容 | 指標 | 結果 |
|---|---|---|---|
| r1 | 軟階梯評估器三版:σ1 平台階梯(`s4_lp_step --mode soft`)、沿邊相干均差、方向選擇梯度 run10(B8–B24)| 召回 ≈0–0.4 / 0.03 / ≤0.06(天然毛束邊 median 14 > 方塊 ΔE 4–12)| 負結果 → 改長直線 |
| r2 | run32 長直線(AC5L)校準 + tails Poisson g10/16/24 × cut1/3 | tails 召回 0.63–0.79 / 天然 0;v48 ❌ 76px(目視 2 段真方塊邊);均色差 19.5→9.8(g16)| 採 g16 cut3 |
| r3 | 全閘 all4(REF v48)+ AC1m + 閘表 + run24 敏感度 + 延續豁免 | **222 項 0 回歸**(+AC5L ✅);setup ×4 逐位元同;AC5x/AC5p/AC5b = v48;AC5w 10/1562、p40 25/2303(+4/+3 px,worst 同);run24 hair_front_left 9px = 天然髮絲由 V 延伸進 H(假陽性)→ 加延續豁免 | **final** |

動作幀變化(>8):Tail_Swish f07 470px(橫向方塊邊柔化)、Arm f18 130、Idle/HT ≤5。`cmp_v48_v49.png` = 線位置 | v48 | v49 | 差×4。

## (m) skirt 左緣 AC5p 4/8 平 tile(385px)目視
袖下脫離小弧條(~10px 寬)、平滑灰紫漸層 = 紗袖下的裙緣陰影色;平均曝光 10.5 幀;AC5w/AC5x 皆過 → **判定可接受,不修**。

## 重現
`rig_v48/all4.sh final <rt> /tmp/w48 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v48/eval`)→ `cp -r /tmp/w48 /tmp/w48ref`
→ `bash rig_v49/build.sh /tmp/w48/final` → `rig_v49/all4.sh final <rt> /tmp/w49 /tmp/w48ref`(`NODE_PATH=$(npm root -g)`;~6 分)
→ AC1m:`bash rig_v42/ac1m.sh rig_v48/cfg_final.json /tmp/w48ref/final <rt>`;`bash rig_v42/ac1m.sh rig_v49/cfg_final.json /tmp/w49/final <rt> /tmp/w48ref/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v48/eval/final rig_v49/eval/final`。
