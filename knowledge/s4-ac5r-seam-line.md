# S4 — AC5r 貼蓋件輪廓 Γ 細線閘(chunk 425,(i2b))

## 問題
AC5g(方向場)對 boot 類皮革近盲(boot_right←boot_left tile 召回 0.14;≤45° 錯向漏)。
實例 v71 Arm_Sway f21:boot_left 擺開後,boot_right 曝光窄帶內出現**第二條亮邊**。
量剖面發現:這條線**正好在 Γ 上(t≈0,1px)**,振幅只有 **ΔL* 3–4**(皮革 L*≈2–6),
v72 的 `--full` 重紋理把 y600/y624 修掉,y576 殘一點(t=0 仍 L 6 vs 周邊 3)。

## 工具 `tools/mesh_gen/s4_ridge_ghost.py`(+ `s4_ac5r_gate.sh`,已進 `rig_v75/all4.sh`)
- Γ = front(bake_census 遮罩,--opaque 250 四動畫曝光聯集)邊界 ∩ α 侵蝕 2px;n = signed-distance 梯度。
- 每 Γ 像素剖面 → 中心 tc 的**對稱細線響應** `sgn·min(|c−c₋₂|,|c−c₊₂|)`(兩側同號)/(½(c+side)+K=3)。
- 24px tile:`score = max|median r(tc∈{0,.5,1})| − max|median r(|tc|∈3..6)|`(**位置自基線**)。
- null:Γ 平移進本件 V(12–64px × 24 向)→ p99;floor .05。判:rate ≤ max(.1, 3×null, 1/n)(孤立 1 tile 容許)∧ 群 ≤2。
- 可判件:目前只有 boot_right(9 tile)與 tails_mass(60 tile)。~2 秒(用 AC5g 的 bc 遮罩)。

## 演進(每一步都是被校準打回來的)
| 版本 | 特徵 | 結果 |
|---|---|---|
| r1 | Hessian 平行脊線 σ1.2,t∈[1,5],12px tile | v71 boot 不旗標;null 只 39 tile;**線在 t=0,不在 t≥1** |
| r2 | near(t0–1)−deep(t2.5–5),12/24/36px | boot V 天然 null p95 4.5 > 幽靈 ΔL 3 → 分不開(絕對 ΔL 不行) |
| r2b | + 相對對比 K | 仍分不開(null p95 ≈ 訊號) |
| r3 | **位置自基線 on−off** | 分開:v71 0.42/0.35/0.24(3 連 tile)vs v72 0.26/0.13 |
| r3b | 雜訊 σ1.5/3 boot 單 tile 誤報 | lim 加 1/n(孤立 1 tile 容許) |
| r4 | tails vcopy(本件 V 紋理平移填 H 帶)11–16 誤報 | 原因:c−½(l1+l2) 對**階梯**有半幅響應 → 改**對稱細線**,vcopy 5–6 → 群 ≤2 後 3/4 過 |

## 校準(`chunk60/audit_425/calib.txt`)
| 案 | boot_right | tails_mass |
|---|---|---|
| v71(真幽靈) | ❌ 3/9 grp3(0.44/0.36/0.23 > thr .215) | ✅ 0/60 |
| v72–v74 | ✅(top 0.129 @288,576 = 殘線,未過 thr) | ✅ |
| v75(本輪修) | ✅ top 0.068(殘線 0.129→0) | ✅ |
| 合成貼 Γ 細線 ΔL ±4 / ±8 | 召回 .78–.89 / .89–1.0 | .17/.40 / .60/.80(亮毛 +4 相對對比小,預期) |
| 同線移到 t=4(位置負對照) | **0** | 0 |
| 雜訊 σ.75/1.5/3 × 3 seed | 9/9 ✅ | 9/9 ✅ |
| vcopy(真實補料型負對照) | — (V 太小無案) | 3/4 ✅(1 案群 3) |
| orig(H 帶換回原圖) | 0 | .08 |

## 教訓
1. **先量剖面再設計特徵**:r1 假設線在 H 內 t∈[1,5],實際在 t=0(切件 α 邊 = 蓋件輪廓本身)。
2. 暗材質上的幽靈用**絕對 ΔL 永遠分不開**(V 天然紋理 p95 已 > 幽靈);能分開的是「**只出現在 Γ 上**」這個位置性。
3. 細線偵測器要對**階梯**零響應,否則任何補料接縫(t=0 換紋理)都會誤報 —— 接縫另有 AC5t_r crack / AC3 系列管。
4. 9-tile 小件的比例閘:1 tile = 11% → 必須容許孤立單 tile,改靠「相連群」判。

## 修補 `tools/mesh_gen/s4_seam_line_fix.py`
H 側 t∈[0,1.5] 沿 Γ 法線抄 t=3 的同件較深 H 像素(只動 front∩α≥250 → setup 不可見)。rig_v75:boot_right 2 tile 99px。
