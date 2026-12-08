# rig_v36(chunk374)— 動畫曲線 C1 化(`smooth: "catmull_c1"`)

layers / rest_fg / 綁定 = rig_v35(不變);cfg_final = v35 + `smooth: "catmull_c1"`。只改 timeline 的 bezier 手柄。

## 改動
- `s4_rig_build_v2.py`:
  - `smooth: "catmull_c1"`:沿用 curve_tools.catmull_smooth 的環形 Catmull-Rom 切線,但**不做** `|dv|<0.05 → EASE` 退回與 cy clamp(這兩處是鍵處速度跳變的來源),改用 `hermite_smooth`(x 手柄 1/3、2/3、y 手柄 = m·dt/3/dv)→ 速度在每鍵兩側相同。
  - `smooth: "hermite"`:wave() 帶精確 sine 導數 `_d`,Hermite 逼近真正弦(對 sine 最大誤差 0.9°→0.07°);Idle 的 v1 params timeline 用 params_tl 同公式重產。輸出前 `strip_d`。**未採用**(見 r1)。
  - 舊 cfg(`smooth: true`)逐位元相同(v35 cfg 重建 cmp IDENTICAL)。
- `s4_rig_motion_metric.py` 加 `stiffness_true`(fps 30000,eps→0 只量鍵處真速度跳變)。fps30 的 `stiffness_ex` 含曲率底 |v''|·eps,純 sine 也非 0 → 不能當「跳變」解讀。

## 輪次(四動畫)
| 輪 | 內容 | stiffness_true I/HT/Arm/Sw | stiffness_ex | AC3p core I/HT/Arm/Sw | 其他閘 | 結果 |
|---|---|---|---|---|---|---|
| v35 | catmull(ease 退回) | 0.057/0.106/0.106/0.123 | 0.115/0.232/0.226/0.292 | 26/100/45/312 | 基線 | — |
| r1 | `hermite` 精確 sine | ≈0 | 0.032/0.07/0.07/0.097 | **104**/**165**/61/296 | AC14u hair_under ❌ 四動畫、Swish AC3s_c ❌ | 棄:形狀更準 = 中段幀位移較大(與 v35 差 ≤1.37°),cluster A 口袋在 Idle f08 夾成封閉洞 73px |
| r2 | `catmull_c1` | ≈0(≤0.0002) | 0.062/0.136/0.133/0.185 | 23/102/45/329 | 全同 v35(AC9c 0、錨 24/0、AC11r 0、AC14u 0 超量、AC12g/g_r 0) | **final** |
| r3 | Swish tails_mass phase 掃描(C1 基底):[0,0,0]/[0,.03,.06]/[0,.09,.18]/[0,.12,.24]/[.12,.06,0] | — | — | Swish 328/293/931/779/418 | 五組 AC9c ❌ 且 AC14u ❌;p0/反向 AC6v2 ❌ | 負:cluster B 非相位可解(再確認 chunk372) |

## 驗證
- r2 timeline 對 v35 最大差 0.038–0.101°;頂點座標最大差 0.29–0.31px(p99 0.17);setup 差 0px;
  每幀 >8 色差 0–3465px(鍵時刻幀 0,中段幀 = 次像素邊緣位移)。`eval/v35_v36_framediff.json`。
- 目視 `velocity_v35_v36.png`:Swish sh_tip 在 0.06s 的速度跳(−1→5 deg/s)、Arm sl_tip 在 2.33s 的跳消失;其他段重合。
- 殘留:C1 非 C2(鍵處加速度轉折仍在,stall_frac 0.033 < 純 sine 0.064)—— 要更像正弦需 r1 路線,但要先解 cluster A 口袋(rig 是在 catmull 輪廓下調的)。

## 重現
`rig_v35/all4.sh final <rt> /tmp/w35 <ref>` 後 `bash tools/mesh_gen/s4_data/chunk60/rig_v36/all4.sh final <rt> /tmp/w36 /tmp/w35`(`NODE_PATH=$(npm root -g)`)。
無上一版 frames 時可先用 v35 自身當 REF(先跑一次 render,再 cp -r 當 refwork)。
