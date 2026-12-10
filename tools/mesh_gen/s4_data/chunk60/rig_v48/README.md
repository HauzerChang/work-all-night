# rig_v48(chunk386)— (l) AC5b 方塊硬接縫閘 + Poisson 接縫柔化

綁定 / cfg 參數 = rig_v47;只換 layers(`build.sh` 逐位元重現 `layers_final`,已驗 REPRO_OK)。

## (l) AC5b:`s4_lp_step.py`
硬邊像素 = 相鄰 ΔLab ≥ 4 且 ≥ 3× 兩側鄰接差(1px 銳利階梯),沿邊連續 ≥ 4px;16px tile 內硬邊數 ≥ max(4, 同件 V 天然 p98) = block tile。
AC5b = 每件 block 率 ≤ 6% 且最大相連 block 群 ≤ 3 tile。校準:tails 硬貼方塊 8px 0.75 / 12px 0.91,天然 1.8%;**1px 羽化方塊召回 ≈0(盲區)**。
探索負結果(LP 相干階梯、16px 網格相位、雙軸能量)見 `knowledge/s4-block-seam-ac5b.md`。

| 版本 | tails_mass block tiles / rate / 最大群 | 原接縫兩側 5px 均色差 中位 / p90 | AC5b |
|---|---|---|---|
| v47 | 20 / 0.101 / 6 tile(上方 L 形方塊角 (160–240, 256–320)) | 9.9 / 15.2 | ❌ |
| telea 對照 | 0 | 8.0 / 12.8(只是硬縫變軟縫 → 落入盲區的假 pass) | ✅(假) |
| **v48(poisson)** | **0 / 0 / 0** | **5.0 / 8.2** | **✅** |

## 修補:`s4_seam_soften.py --mode poisson`
Ω = dilate(seam, 6) ∩ α ∩ H;導引 = 原相鄰差,接縫跨越對設 0;Dirichlet 邊界 = Ω 外原值 → 4635px(只 H)。
r4:Poisson 讓 tile (108,444) 變平(AC5p 新塊 136px)→ 只對碰到 Ω 的 AC5p 新塊 `s4_hf_inject --ew 40`(327px)→ AC5p 回到 v47 值。

## 輪次
| 輪 | 內容 | 指標 | 結果 |
|---|---|---|---|
| r1 | 評估器:LP 相干階梯 → 網格相位 → 雙軸能量 → 1px 硬階梯 | 前三者正召回 0 / 無峰 / 3.2% vs 2%;硬階梯 V 0.10% vs H 0.45%,校準召回 0.75–0.91、天然 1.8% | AC5b 定案;v47 tails ❌ 20 tile |
| r2 | Poisson vs TELEA 柔化 + 獨立均色差量測 | 兩者 AC5b ✅;均色差 poisson 5.0 / telea 8.0(v47 9.9) | 採 poisson |
| r3 | 全閘 all4(REF v47)| 0 回歸;AC5p tails 2→3 tile(新塊 136,29% 在 Ω) | 副作用 → r4 |
| r4 | 新平塊再注入 HF → 全閘 all4 + AC1m + 閘表 | 221 項 **0 回歸**(+AC5b ✅);setup ×4 逐位元同;AC5p = v47(765/9276);AC5x Σw 27093→26894;AC5w 10/1558、p40 25/2300 | **final** |

動作幀變化(>8):最大 Tail_Swish f11 274px、Arm f06 159、HT f15 133、Idle f06 113。`cmp_v47_v48.png` = tails_mass 層 v47 | v48 | 差×4。

## 重現
`rig_v47/all4.sh final <rt> /tmp/w47 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v47/eval`)→ `cp -r /tmp/w47 /tmp/w47ref`
→ `bash rig_v48/build.sh /tmp/w47/final` → `rig_v48/all4.sh final <rt> /tmp/w48 /tmp/w47ref`(`NODE_PATH=$(npm root -g)`;~6 分)
→ AC1m:`bash rig_v42/ac1m.sh rig_v47/cfg_final.json /tmp/w47/final <rt>`;`bash rig_v42/ac1m.sh rig_v48/cfg_final.json /tmp/w48/final <rt> /tmp/w47/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v47/eval/final rig_v48/eval/final`。
