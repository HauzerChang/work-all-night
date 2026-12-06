# rig_v25(chunk362)— census 天然直輪廓排除(--nat)+ sash 布片 / 肩頸框裁改歸

- **評估器**:`s4_cut_census.py --nat`(每段連續邊在原圖量「內 1–2px vs 外 2–3px」Lab ΔE 中位 ≥15 且 L 階符號一致度 ≥0.95 → 天然輪廓不計)。
  正對照 12 對真切全保留(v19 hair_main/sleeve/hand/sash|tails_mass、v24 head|sleeve_left、sleeve_left|rest_torso、skirt、hfr×2、rest_sleeve_r、fox_ears、head|hfl、belt),
  負對照 4 對天然輪廓全排除(v24 boot_right/boot_left/hand_right|rest_tails_r、hand_left|tails_mass)。門檻穩定窗 de 15–17 × sign 0.9–1.0;de≤12 開始誤吃真切段。
  標註圖:`eval/census_nat_labels_{1,2}.png`(左原圖、右綠 = 判為硬切的邊)。run.sh 的 AC11c 改用 `--nat`,舊定義另存 `census_raw.json`(只報告)。
- **layers**:`build.sh`(基底 rig_v24/layers_final + rig_v15/rest_fg_v15.png → `layers_final` + `rest_fg_v25.png`):
  (1) `s4_rest_to_layer.py` sash 右側薰衣草布片 306px rest→sash_train;(2)(3) `s4_color_reassign.py --clear` head 肩圓頂 715px + 頸下胸口 241px → sleeve_left,夾層隱藏底墊清 α。
- 一鍵:先 `bash rig_v24/all4.sh final <rt> /tmp/w24 /tmp/w23`(REF)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v25/all4.sh final <rt> /tmp/w25 /tmp/w24`。

| | AC11c(nat) Idle/HT/Arm/Swish | AC11c_raw | 其他閘 |
|---|---|---|---|
| v24 | 9/11/9/9 | 13/15/13/13 | 全過 |
| r1 sash 布片 | 8/10/8/8 | 11/13/11/11 | 全過;setup ROI 誤差 0.021→0.002(補 7 個 α≈9–16 針孔) |
| r2 head 肩→sleeve | 7/9/7/7 | 10/12/10/10 | 閘全過但 **setup 403px 錯**(hfl/choker 隱藏底墊蓋到肩)→ 棄 |
| r3 + `--clear` | 8/10/8/7 | 11/13/11/10 | setup head ROI 誤差 52→26;殘 head\|sleeve x=262 縱切 23px |
| r4 / final + 頸下胸口 | **7/9/7/7** | **10/12/10/10** | 全過;AC13f max 14→10(Arm);AC9c(REF v24)≤15 |

已知殘留:Head_Tilt 極端幀頸肩交界 (257–261,194–198) ≈15px 暗點(choker/hfl 跟頭動、肩改靜止後蓋上去;v24 是整片肩跟頭動)。
