# rig_v51(chunk389)— (p) AC12v 蓋件夾縫帶閘 + 改歸修「袖口殘影」

綁定 / cfg 參數 = rig_v50;只換 layers(`build.sh` 兩段逐位元重現 `layers_final`,已驗 REPRO_OK)。

## 查因
STATE (p)「tails 曝光 H 裡的袖緣殘留線」實為 **V 裡的切件歸屬錯**:sleeve_left 袖口荷葉邊外條與袖身間 5–8px 紗帶落在 tails_mass(setup 可見),
袖一動帶留在尾巴上、袖子出現透空縫。`cmp_v50_v51.png`(上 Tail_Swish f09、下 Arm_Sway f12;v50 | v51 | 差 >8)。

## AC12v:`s4_gap_band.py`
C 閉運算 k15 夾住的 P setup 可見細帶(半寬 ≤6、面積 ≥30、夾住度 ≥0.55);平衡 kNN(7-NN,C 旁 vs P 環各 ≤400)投票像 C ≥0.65;每對像-C 面積 ≤60。
校準 `ac12v_v50_calib.json`:正對照(C 內 4–10px 挖帶塞給 P)召回 0.94/33;天然帶投票中位 0.54。

| 版本 | AC12v | sleeve\|tails | sash\|tails | hair_main\|sleeve | hfl\|choker |
|---|---|---|---|---|---|
| v50 | ❌ | 516 | 319 | 37 | 49 |
| **v51** | **✅** | 0 | 0 | 0 | 0 |

## 輪次
| 輪 | 內容 | 指標 | 結果 |
|---|---|---|---|
| r1 | AC5e H 輪廓回聲(`s4_contour_echo.py`,法線剖面 step/ridge,null 平移進 V)| null p99 tails step 43.7 → 正對照召回 0.12–0.23;袖口殘影不在 H(遮罩圖證實在 V)| 負結果 → 改判 V 夾縫帶 |
| r2 | AC12v(NN 色距版 → 平衡 kNN 版);改歸 + TELEA + 隨機鄰域 HF | NN 色距 0–3 無鑑別;kNN 召回 0.94;隨機 HF 目視雜點 | 評估器採 kNN;補法棄 |
| r3 | 改歸 + TELEA → `s4_flow_smooth`(ρ8 σa3 L8 ×2 HF1.0 grow3 close5)| AC12v 921→0;目視毛束;全閘 0 回歸但 AC5x tails 塊 8→35(sash 帶下 TELEA 混 sash 色)| 段 A |
| r4 | 袖外 1–3px rim 平衡 kNN | 全件對天然 AA 外緣 0.14–0.80 像 C,袖口 rim 不突出 | 負結果,不修 |
| r5 | 段 B `s4_mimic_fill --min-blob 20`(tails)→ 全閘 all4(REF v50)+ AC1m + 閘表 | AC5x tails 35→15(worst 回 hfl 33)、Σw 27193→25987;**224 項 0 回歸**(+AC12v ✅) | **final** |

setup ×4:RGB 逐位元同;α 5px 254→255(舊袖 α 邊雙線性取樣,現已補滿)。
AC5p tails rate 0.004→0.012、最大塊 70→144(門檻 0.06 / 576,✅;新增平 tile 在 (132,360),因袖形變導致曝光略增 36981→37561)。AC5b Σ 356→497(✅,tails 1 tile)。

## 重現
`rig_v50/all4.sh final <rt> /tmp/w50 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v50/eval`)→ `cp -r /tmp/w50 /tmp/w50ref`
→ 段 A `bash rig_v51/build.sh /tmp/w50ref/final /tmp/b51` → `rig_v51/all4.sh final <rt> /tmp/w51pre /tmp/w50ref`
→ 段 B `bash rig_v51/build.sh /tmp/w50ref/final /tmp/b51b tools/mesh_gen/s4_data/chunk60/rig_v51/layers_final /tmp/w51pre/final`
→ `rig_v51/all4.sh final <rt> /tmp/w51 /tmp/w50ref`(`NODE_PATH=$(npm root -g)`;~5 分)
→ AC1m:`bash rig_v42/ac1m.sh rig_v50/cfg_final.json /tmp/w50ref/final <rt>`;`bash rig_v42/ac1m.sh rig_v51/cfg_final.json /tmp/w51/final <rt> /tmp/w50ref/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v50/eval/final rig_v51/eval/final`。
