# rig_v37(chunk375)— 評估器版:曝光圖 draw-order 修正 + AC5g 袖擺開曝光區殘影/碎點閘(rig = v36)

layers / rest_fg / 綁定 / cfg = rig_v36(`cfg_final.json` 逐位元相同)。只改評估器。

## 改動
- **`s4_exposed_hidden.py` bug 修正**:遮擋只算 draw order 在本件**之上**的 slot。舊版把所有其他 slot(含畫在 tails_mass 下面的 `hair_under2`/`hair_under`/`rest_tails_r` 底墊)都當遮擋 → 底墊上方的曝光漏算。
  - `--legacy-cover` 重現舊值(Arm_Sway exposed 20836,與 v36 eval 逐值相同);新版 25227(+21%),新 ⊇ 舊。
  - 正對照:chunk368 的「f04/f06 臂上緣藍灰點」6 個像素中 5 個由 exposed=False → True(第 6 個 (219,262) 是映射邊界)。
  - 影響:AC5h(hand_left)zone 2558/2804/4205/5943 → 2642/2878/4463/5951,四動畫仍 ✅;AC5h_hr 不變。AC5t / patch_fill 若再用要以新 exp 重跑。
- **新閘 AC5g**(`s4_ghost_gate.py`):zone = exposed ∩ sleeve_left setup 足跡 ∩ tails α≥128;16px tile 的 fgn(到可見區 k-means(12) 的 Lab 距離 > p98)與 spk(ΔE>25 的 1–6px 碎點密度);門檻 = 可見區 tile 的 p98,AC5g = flag 比例 ≤ 2×負對照率(0.083)。
  - 校準(Arm_Sway):負對照原圖 0.0、正對照「貼前件 setup 像素」殘影 0.5、碎點注入 4% 0.5 / 6% 0.73 / 10% 0.94 ✅;**2% 注入 0.042 測不到**(偵測下限 ≈ 天然密度 0.49% 的 8×)。
- **`s4_render_speck.py`**(只報告):合成幀中最上層 = tails_mass 且在 sleeve 足跡(外擴 4px)內的 1–6px 碎點數/幀。
- `s4_hidden_despeckle.py`:`--mode lab`、`--mask`、`--target`(依 ΔE 由強到弱換到密度 = target)。

## 輪次
| 輪 | 內容 | AC5g flag I/HT/Arm/Sw | 渲染碎點 mean I/HT/Arm/Sw | zone 碎點密度(×可見區 0.0049) | 其他閘 | 結果 |
|---|---|---|---|---|---|---|
| v36 | 基線(新曝光重算) | 2/3/1/1 ✅ | 16.9/21.3/21.9/15.4 | 1.37/1.61/1.10/0.80 | — | — |
| r1 | 曝光修正 + AC5g 建閘 | — | — | — | AC5h zone +0–6%,四動畫 ✅ | 評估器採用 |
| r2 | zone 內 lab 去碎點(d25,2 iter,120px) | 0/0/0/0 | 16.7/20.7/19.8/14.4 | **0.12/0.08/0.06/0.02** | 全同、setup 差 0 | 棄:比天然乾淨 10×(平塗化,Er 1.19→1.15) |
| r2' | d35/45/55 | — | — | 1.3–1.6(不降) | — | 負:換中值把大塊切成新小點,非單調 |
| r3 | 密度對齊(`--target 0.0049`,強者先換) | 1/2/0/0 | 17.2/21.6/21.7/15.2 | 1.37/1.61/1.10/0.80 | 全同 | 只換 6px = 聯集 zone 已在天然密度,無超量可去 |

## 結論
- 「f04/f06 臂上緣藍灰點」= 天然毛紋碎點密度(zone 0.8–1.6× 可見區);f04/f06 渲染計數 17/23 在 f00 19 與其他幀 13–35 的波動內。**不是缺陷,不改圖**。
- 真正的問題是曝光圖低估 21%(evaluator bug),已修。

## 重現
`rig_v36/all4.sh final <rt> /tmp/w36 <ref>` 後 `bash tools/mesh_gen/s4_data/chunk60/rig_v37/all4.sh final <rt> /tmp/w37 /tmp/w36`(`NODE_PATH=$(npm root -g)`)。
r2/r3 layers:`s4_hidden_despeckle.py --layers rig_v35/layers_final --out <L> --setup-slots <w36 Arm fr/slots> --order <slots> --slot tails_mass --mode lab --d 25 --maxpx 6 --mask rig_v37/zoneZ_v36.png [--target 0.0049 --iters 1]`(cfg_r2/r3 指向 /tmp,需先重產)。
