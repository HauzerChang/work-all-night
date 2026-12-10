# rig_v50(chunk388)— (o) AC5o 紋理相干崩塌閘 + 沿流向 LIC 修補 mosaic

綁定 / cfg 參數 = rig_v49;只換 layers(`build.sh` 逐位元重現 `layers_final`,已驗 REPRO_OK)。

## (o) AC5o:`s4_tex_coh.py`
結構張量相干(Lab-L σ0.7、ρ4)12px tile 平均;thr = 同件 V tile p5;曝光 H low 比例 ≤0.10 且最大群 ≤ max(4, V 群)。
校準(`ac5o_v49_calib.json`,36×36 合成 mosaic B4–B12):tails 1.0/0.98/1.0/0.78、天然 0;hair_main 1.0/0.93/0.8/0.28;skirt 0.85/0.53/0.28/0.05。

| 版本 | tails low tile / H tile | 最大群 | AC5o | AC5p tails rate | 獨立尺度(σ1 ρ8)low 區相干中位 |
|---|---|---|---|---|---|
| v49 | 51 / 221(0.23)| 26 | ❌ | 0.008 | 0.25(V p5 0.33 / p50 0.66)|
| coh_refill(大塊搬移,最佳)| 44 | 18 | ❌ | — | — |
| flow_smooth 無 HF | 14 | 4 | ✅ | 0.149 ❌ | — |
| **v50(flow_smooth ρ8 σa3 L8 ×2 + HF 1.0)** | **9(0.04)** | **3** | **✅** | **0.004** | **0.46** |

## 輪次
| 輪 | 內容 | 指標 | 結果 |
|---|---|---|---|
| r1 | 評估器:方向差(`s4_tex_break.py`)→ 短軸向線 → 平坦/峰度 → **相干崩塌** | 方向差召回 0.03–0.48、軸向線/平坦 0;相干 B4–B12 0.78–1.0、天然 0;v49 tails ❌ 0.23/群 26(目視 = mosaic)| 採相干 |
| r2 | `s4_coh_refill.py` 大塊相干搬移 cell 32/48/64 × Poisson/膜/raw × 方向 SSD 0–1000 × 禁重用 | low 51 → 43–61;清 36 新生 35(接縫方向相衝);seamlessClone 相干 0.51→0.36 | 負結果 |
| r3 | `s4_flow_smooth.py` 沿流向 LIC(ρ8/10/14、σa 3/4、1–2 次)+ HF 0/0.8/1.0/1.3 | 無 HF:AC5o ✅ 但 AC5p ❌ 0.15;HF 1.0:AC5o 9/群 3、AC5p 0.004、HF 比 1.06 | 採 HF 1.0 |
| r4 | 全閘 all4(REF v49)+ AC1m + 閘表 | **223 項 0 回歸**(+AC5o ✅);setup ×4 逐位元同;AC5w Σw 1562→1505、p40 2303→2254、AC5p Σw 9276→9077、AC5x Σw 26894→27193(+1.1%,worst 同)、AC5b tails 1 tile(群 1,✅)| **final** |

LP(σ4)ΔE 中位 1.2 / p95 4.0(不改色)。動作幀變化最大 Tail_Swish f06–f08 ~1.6k px(袖下紗後 tails 曝光區);`cmp_v49_v50.png` = v49 | v50 | 差 >8。

## 重現
`rig_v49/all4.sh final <rt> /tmp/w49 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v49/eval`)→ `cp -r /tmp/w49 /tmp/w49ref`
→ `bash rig_v50/build.sh /tmp/w49ref/final` → `rig_v50/all4.sh final <rt> /tmp/w50 /tmp/w49ref`(`NODE_PATH=$(npm root -g)`;~6 分)
→ AC1m:`bash rig_v42/ac1m.sh rig_v49/cfg_final.json /tmp/w49ref/final <rt>`;`bash rig_v42/ac1m.sh rig_v50/cfg_final.json /tmp/w50/final <rt> /tmp/w49ref/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v49/eval/final rig_v50/eval/final`。
