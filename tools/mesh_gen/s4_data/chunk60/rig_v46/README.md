# rig_v46(chunk384)— (j) AC5w ring pad 敏感度校準 + tails_mass 平塊 exemplar 重補

綁定 / cfg 參數 = rig_v45;只換 layers(`build.sh` 逐位元重現 `layers_final`,已驗 REPRO_OK)。

## (j) pad 敏感度
`s4_weird_fill --calib` 的正對照是「全域離色域」色 → 任何 pad 都 16/16,**無鑑別力**。新 `s4_weird_pad_calib.py`:
- 負對照(深洞版):V 內留一圓盤 r=15/30/45;
- 正對照(錯位移植):本件自己的 V 色,取自 ≥far px 外、且與方塊 near px 內 V 色距 ≥25。

| 定義 | pad 32 | 40 | 48 | 64 | 96 |
|---|---|---|---|---|---|
| 正(near 60)tails / boot_right / hair_main | 13/16 · 16/16 · 3/3 | — | 10/16 · 13/16 · 0/3 | 7/16 · 7/16 · 0/3 | 1/16 · 3/16 · 0/3 |
| 正(near 120,strict)tails / boot_right | 16/16 · 7/7 | 16/16 · 7/7 | 16/16 · 7/7 | 14/16 · 7/7 | — |
| 負 r45 tails | 0.24% | 0.23% | 0.23% | 0.23% | — |
| v45 真資料 AC5w worst | **88 ❌**(假陽性:正常中灰毛束,最近同色 V 76px) | **64 ❌**(真:平塊方斑 (244,352),最近同色 V 89px) | 10 ✅ | 6 ✅ | 0 ✅ |

near 60 定義太寬(真資料合理毛色最近同色 V 可在 76px)→ 改 strict(near 120):pad 32–48 全召回、64 開始掉。
**決策**:主閘維持 pad 48;pad 32 真資料假陽性 → 不用;pad 40 抓到真平塊 → 加 `AC5w_p40`(all4.sh 尾,`eval/<tag>/All/ac5w_p40.json`)當敏感度帶閘。

## 修補輪次
| 輪 | 內容 | AC5w p48 worst/Σw | AC5w p40 worst/Σw | AC5x worst/Σw | 閘全表 vs v45 | 結果 |
|---|---|---|---|---|---|---|
| v45 | — | 10 / 1895 | 64 ❌ / 3213 | 33 / 27025 | — | 基線 |
| r1 | pad 32 → 判 88px 毛束 | — | — | — | — | **棄判據**(目視:合理毛束) |
| r2 | strict 正對照重校 → pad 40 帶 | — | — | — | — | 判據定案 |
| **r3** | p40 ≥30px 三塊外擴 25px(2754px,只 H)→ `s4_patch_fill` patch13+EM4 → `s4_hidden_merge` α≥250 | **10 / 1474** | **25 ✅ / 2217** | 33 / 27039 | **0 回歸(218 項,含 AC1m)** | **final** |

setup 合成逐位元同(Idle/Arm_Sway setup.png diff 0);動作幀每幀變化 ≤355px(Arm_Sway f18 袖|身縫條)、Tail_Swish 最大 1033。
patch_fill 內部 bstep(目標區方塊階)34.56→35.18(+1.8%,非 run 閘,記錄)。
`cmp_v45_v46.png`:上 = pad 32 假陽性毛束(放大)| 中 = pad 40 平塊(原圖 | v45 tails 層 | 標記)| 下 = Arm_Sway f18 v45 | v46 | 差。

## 重現
`rig_v45/all4.sh final <rt> /tmp/w45 /tmp/none`(**注意:會覆寫 rig_v45/eval/final 成無 REF 版 → 事後 `git checkout -- rig_v45/eval`**)→ `cp -r /tmp/w45/final /tmp/w45ref/final`
→ `bash rig_v46/build.sh /tmp/w45/final` → `rig_v46/all4.sh final <rt> /tmp/w46 /tmp/w45ref`(`NODE_PATH=$(npm root -g)`)
→ AC1m:`bash rig_v42/ac1m.sh rig_v45/cfg_final.json /tmp/w45/final <rt>`,再 `bash rig_v42/ac1m.sh rig_v46/cfg_final.json /tmp/w46/final <rt> /tmp/w45/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v45/eval/final rig_v46/eval/final`。
