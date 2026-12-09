# rig_v42(chunk380)— 靴隱藏區大片純黑重補 + AC1m(動作幀 wrong-top)評估器

綁定 / cfg 參數 = rig_v41;只換 layers(`build.sh` 逐位元重現)。

## (e) AC1m:AC1b 延伸到動作幀 → 結論:動作幀 wrong-top 化約為 setup wrong-top(AC1b)+ 位移帶
`s4_motion_wrongtop.py`:每件 layer 產「類別碼」貼圖(R = V 可見/H 隱藏補料,G/B = setup 畫布 x/y),同 cfg 重建、PER_SLOT 渲染(`ac1m.sh`)。
每幀旗標:最上層 T 為 H、其下有 V 件 L、色差 >40。每塊量 thick(2×最大距離變換)與 rel(T/L setup 來源座標差中位數)。
- v41 四動畫:setup 0 塊(自洽);動作幀最大 72px(boot_right H 蓋 rest_tails_r),**thick 5.5 ≤ rel 7.2** → 全是位移帶(件相對移動自然露出),wrong-top 0。
- **正對照 v40 失敗是結構性的**:v40 的 wrong-top 在 setup 就是最上層 → 被編成 V,碼無法知道它錯。剛體運動下 H 蓋 V 的厚度 ≤ 相對位移(setup 時 L 可見處 T 不在其上)→
  動作幀「超出位移」的 wrong-top 只可能來自 setup 已錯(= AC1b 的職責)或非剛體拉伸。故 AC1m 只作報告(`ac1m.sh`,不進 run.sh),AC1b 是完整閘。

## 副產發現:boot 隱藏區大片純黑(AC7 對 boot_* --natural 豁免)
類別碼曝光量測:boot_right 的 H 區(setup 被 boot_left/sash_train 蓋)**每幀露出 1.5–1.7k px**,其中有 1625px 純黑連通塊(V 區最大天然黑塊 365);
Head_Tilt f19 (295,680) 呈鋸齒黑缺口。`s4_hidden_flat_fix.py`:只在 H 區、max<10 連通塊 ≥ min-area → TELEA 以件自身像素外推(V 區不動)。

## 輪次
| 輪 | 內容 | 曝光純黑最大塊 / Σ(HT,boot_right) | boot_left 曝光黑 Σ | 閘全表(vs v41,200 項) | setup 差 | 結果 |
|---|---|---|---|---|---|---|
| R1 | AC1m 評估器(v41/v40) | — | — | — | — | v41 位移帶、v40 正對照結構性抓不到 → 只報告 |
| r1 | flat-fix 門檻 = V 最大黑 ×1.5(547/279) | 98 / 1043→718 | 56→0 | 0 回歸 | 0 | 缺口塊(147px 件)仍在 |
| **r2** | --min-area 100 | **12** / 255 | 0 | **0 回歸** | **0**(逐位元) | **final** |

AC1m(v42):四動畫 wrong-top 0、動作幀最大位移帶 72→51、相對 v41 新增旗標 0。AC5f/AC5cv 等數值與 v41 同。

## 目視
`cmp_v41_v42.png`(src | v41 | v42;上 Head_Tilt f19、下 Idle f00):boot_right 右緣黑缺口消失,轉為皮革暗色漸層。

## 重現
`rig_v41/all4.sh final <rt> /tmp/w41 <ref>` → `bash rig_v42/build.sh /tmp/w41/final/Idle/fr` → `rig_v42/all4.sh final <rt> /tmp/w42 /tmp/w41`(`NODE_PATH=$(npm root -g)`)
→ `python tools/mesh_gen/s4_gate_table.py rig_v41/eval/final rig_v42/eval/final`;AC1m:`bash rig_v42/ac1m.sh rig_v42/cfg_final.json /tmp/w42/final <rt> [/tmp/w41/final]`。
