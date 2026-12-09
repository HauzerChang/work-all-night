# rig_v43(chunk381)— (f) 曝光補料普查 + AC5x「擬態補料」閘 + 兩段重補

綁定 / cfg 參數 = rig_v42;只換 layers(`build.sh` 逐位元重現)。

## AC5x:隱藏補料擬態蓋件(`s4_exposure_census.py`)
隱藏補料(H:setup 時 draw order 上層件 α≥128 蓋住)在動作中露出時應延續**本件**質感。錯誤型:補料取原圖 = 蓋件顏色
(例 boot_right 在 sash_train 下補成白紫條)→ 蓋件移開時像殘影黏在本件上。
每件每 H 像素(Lab):own = 本件 V 像素遮罩高斯均值(σ6,不足退 σ18),cov = 原圖色;
**mimic = d_own>25 且 d_cov<12 且 d_own−d_cov>15**;曝光 = `s4_exposed_hidden` 四動畫 count。AC5x:每件曝光擬態最大連通塊(open 2×2)≤ 40。
- **sheer 豁免**(預設 `sleeve_left`):紗袖 α=255 但畫面透出底下毛 → 被它蓋處原圖 ≈ 本件,取原圖色合理(另報 `mimic_sheer_exp`)。
- 修 bug:H 用 setup 渲染 draw order 判,不用 manifest z(sleeve_left 在 hair_main 之上,z 判會把 1 萬 px 誤當 H)。

### 校準(`s4_exposure_calib.py`,曝光 H 區 7×7 合成方塊,8 件 16 塊)
| 對照 | 方塊內容 | 旗標 >30% | 新增旗標 >30% |
|---|---|---|---|
| 正(無 sheer 豁免) | 原圖色(擬態) | 16/16 | — |
| 正(sheer 豁免) | 原圖色 | 10/16(漏 6 全在 sleeve_left 下 = 設計豁免;豁免外 10/10) | — |
| 負 | 件自身 TELEA 外推 | 4/16(皆 boot_right 方塊落在既有擬態區,鄰居即擬態)| **0/16** |
真實正對照:boot_right (216,787) 13×44 白紫條(目視,`cmp_v42_v43.png` 下排)。

## 輪次
| 輪 | 內容 | AC5x 最大塊 | Σ曝光擬態 px / 幀加權 | 閘全表 vs v42(200 項) | setup 差 | 結果 |
|---|---|---|---|---|---|---|
| v42 | — | **242** ❌(boot_right)| 2223 / 55921 | — | — | 基線 |
| r1 | `s4_mimic_fill` ≥40px:boot_right(860px)/leg_right(248)/tails_mass(822) | 36 ✅ | 1404 / 32345 | 0 回歸 | 0 | 採 |
| r2 | r1 + 全件 ≥20px(含 hair_main/hfl/choker 頸部) | 19 ✅ | 1127 / 25348 | **AC12n ❌ Idle/HT/Arm**(hfl 頸肩暗 8 > 4) | 0 | 棄 |
| **r3** | r1 + ≥20px 只 tails_mass/boot_right/boot_left/hair_front_right(335px) | **33** ✅(hfl 頸部,保留)| **1222 / 27620(−49%)** | **0 回歸** | **0(逐位元)** | **final** |

AC1m(v43 vs v42):wrong-top 0;AC1m_r new_max 1px(Idle/HT/Arm,位移帶單像素;AC1m 本就只報告,chunk380 決定)。AC5t rate 四動畫與 v42 同。

## 決策 / 發現
- 頸部(hair_main/hair_front_left/choker ~(263,195))的「擬態」補料是**保護色**:改成本件外推會把暗髮色帶到頸肩(AC12n 抓到)→ 不補。
- tails_mass 在 sleeve_left 下的原圖色補料不算錯(紗透毛);該區由 AC5h/AC5g 把關。

## 目視
`cmp_v42_v43.png`:上三排 = Tail_Swish f21 / Head_Tilt f23 / Arm_Sway f23(原圖 | v42 | v43 | 差異遮罩):靴左緣 sash 色殘影條 → 皮革暗色;
下排 = boot_right 圖層(原圖 | v42 | v42 擬態 | v43 r1 | r1 擬態)。綠 = 透明(既有口袋,不變)。

## 重現
`rig_v42/all4.sh final <rt> /tmp/w42 <ref>` → `bash rig_v43/build.sh /tmp/w42/final <rt> /tmp/b43` → `rig_v43/all4.sh final <rt> /tmp/w43 /tmp/w42`(`NODE_PATH=$(npm root -g)`)
→ `python tools/mesh_gen/s4_gate_table.py rig_v42/eval/final rig_v43/eval/final`;
AC5x:`python tools/mesh_gen/s4_exposure_census.py rig_v43/layers_final assets/jiuwei_yanlian_char_crop.png /tmp/w43/final --json ...`(約 80 秒)。
