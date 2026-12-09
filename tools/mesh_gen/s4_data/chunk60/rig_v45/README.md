# rig_v45(chunk383)— (h) 怪補料 AC5w 閘 + 修補;(i) REF 不存在不再崩

綁定 / cfg 參數 = rig_v44;只換 layers(`build.sh` 逐位元重現 `layers_final`)。

## (h) 判定
AC5x 的 tails_mass `d_own` 中位 50 = 多色件**高斯均值假象**。新 `s4_weird_fill.py`(AC5w)以「環帶局部色域」判:
v44 真怪補料只有 tails_mass 靴下暗筆觸 2 塊(50/44px)。見 `knowledge/s4-weird-fill-ac5w.md`。

| 輪 | 內容 | AC5w worst | Σweird_exp_w | 閘全表 | 結果 |
|---|---|---|---|---|---|
| v44 | — | 50 ❌(ring) | 2262 | — | 基線(`eval/base` 重現 v44:0 差) |
| r1 | λ 時空版判據 → patch_fill 7960px(袖下) | λ:1323→1253 | — | 未跑 | **棄**:判據被洞深混淆(離 V 遠即判怪) |
| **r2** | ring 判據 → `s4_mimic_fill` ≥20px(274px,只 H) | **10 ✅** | 1895 | **0 回歸**(210) | **final** |
| r3 | r2 上再補 ≥8px(228px) | 21 | 1440 | 0 回歸 | 棄:TELEA 小塊生新怪塊(10→21)、AC5x Σ 1213→1215 |

final:218 項(含 AC1m)vs v44 **0 回歸**,新 AC5w ✅;setup 合成逐位元同;動作幀每幀變化 ≤36px(Tail_Swish 靴緣)。
`cmp_v44_v45.png`:上 = 原圖 | v44 tails 層(黃 = 怪塊)| v44 | v45;下 = 原圖 | v44 Tail_Swish f02 | v45 | 差×8。

## (i)
`run.sh`:REF 目錄不存在 → 警告並 unset(全 REF 閘略過);`s4_render_holes.py --ref` 不存在 → 警告略過。
首跑可直接 `all4.sh <tag> <rt> <W> /tmp/none`,再 `cp -r <W>/<tag> <ref>/final` 當 REF 重跑。

## 重現
`rig_v45/all4.sh base <rt> /tmp/w45b /tmp/none`(cfg_base = v44)→ `cp -r /tmp/w45b/base /tmp/w45ref/final`
→ `bash rig_v45/build.sh /tmp/w45ref/final /tmp/b45`(→ layers_final)→ `rig_v45/all4.sh final <rt> /tmp/w45 /tmp/w45ref`(`NODE_PATH=$(npm root -g)`)
→ `python tools/mesh_gen/s4_gate_table.py rig_v44/eval/final rig_v45/eval/final`;AC1m:`bash rig_v42/ac1m.sh rig_v45/cfg_base.json /tmp/w45ref/final <rt>` 再 `bash rig_v42/ac1m.sh rig_v45/cfg_final.json /tmp/w45/final <rt> /tmp/w45ref/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/。
