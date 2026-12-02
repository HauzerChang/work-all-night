# S4 rig_v2:骨鏈 weighted mesh + 接縫評估器 AC3s + 隱藏補圖區 Poisson 銜接 (chunk 338, 2026-12-02)

承 `s4-rig-v1-idle.md`(AC3 縫隙 384px 卡在「尾巴整塊旋轉」)。本輪不等 bridge 第三輪,改從 rig 結構與評估器下手。

## 新工具
| 檔 | 用途 |
|---|---|
| `s4_rig_build_v2.py --cfg` | 在 v1 build 上後處理:`smooth`(curve_tools.catmull_smooth 穿透式切線)、`chains`(region→weighted mesh,依離身體錨線距離 s 分配 anchor→根→中→尖 權重,smoothstep 交接)、`rest_split_v2`(肩部切線上緣也重疊 8px)、`layers`(換圖層來源) |
| `s4_rig_render.js` + `PER_SLOT=1` | 每幀另輸出每 slot 單獨渲染 → `slots/fNN_<slot>.png` |
| `s4_rig_eval.py` AC3s | **接縫主閘**:洞 −(任一 slot 本幀自身 9px 閉包內天然縫)− 離本幀外輪廓 ≤5px 的凹角元件。每幀 ≤60px 且最大連通 <25 |
| `s4_rig_hole_probe.py` | 洞連通塊 → 質心 + setup 所屬層,定位要修哪件 |
| `s4_rig_motion_metric.py` | stiffness_ex(排除 ears 抽動,否則 54 主導)+ stall_frac(|v|<10% 峰值時間比;純正弦 0.067) |
| `s4_seam_harmonize.py` | 隱藏補圖區(本件 ∩ 前方件聯集,setup 不可見)自寫稀疏 Poisson:引導=補圖梯度,Dirichlet=可見本件像素,透明=Neumann |
| `s4_hidden_step_metric.py` | 隱藏/可見交界亮度階梯 vs 天然紋理基線 |

## AC3s 校準(先校準才採用)
| 案例 | 預期 | AC3s 最大幀 |
|---|---|---|
| ctrl_zero(全部幅度 0) | 0 | **0** ✅ |
| ctrl_shift(skirt +25px、hand_l −25px) | 大 | **284**(連通 217)✅ 擋 |
| ctrl_v1default(v1 原始大幅度) | 大 | **590** ✅ 擋 |
| ctrl_shift 8px 版 | ≈ 基線 | 無增量 —— 8px < 底墊 bleed 12px,本來就不該裂,合理 |
舊 AC3 把「尾毛/髮絲天然縫隨擺動移位」也算穿幫 → 降為報表;AC3s 只算部件之間裂縫。

## 5 輪(r1–r5)
| 輪 | 改動 | 舊 AC3 洞 max | AC3s 縫 max / 連通 | stall_frac | stiffness_ex | tails p95 | 判定 |
|---|---|---|---|---|---|---|---|
| base(v1 r5) | — | 384 | 46 / 45 ❌ | 0.083 | 0.071 | 8.86 | — |
| r1 | catmull_smooth 全 timeline | 384 | — | **0.033** | 0.103 | 9.06 | 去走走停停 |
| r2 | tails_mass → weighted mesh(629 頂點)錨 hip + tl_root/mid/tip 0.8/1.0/1.4° lag .2/.28/.36 | 293 | 53 / 45 ❌ | 0.032 | 0.111 | 9.62 | 縫:右肩切線、髮/袖/尾交角 |
| r3 | rest 肩切線上緣重疊;hair_main → weighted mesh(293 頂點)錨 head + hr_mid/tip | 244 | **8 / 3** ✅ | 0.032 | 0.109 | 8.77 | AC 全過(AC3s) |
| r4 | 尾 1.3/1.8°、髮 1.4° 加大末梢 | 277 | 12 / 3 ✅ | 0.032 | 0.106 | 10.0 | **目視:sash 擺動露出尾巴補圖硬邊白線** |
| r5 | `s4_seam_harmonize` Poisson 銜接 tails 隱藏區 | 277 | 12 / 3 ✅ | 0.032 | 0.106 | 9.99 | 白線消失(目視 f09 對照) |
AC1(色差 0.56 / IoU 1.000)、AC2、AC4 全程 ✅。validator_v1:valid,0 warning。

## 學到的
- **整塊件的天然縫 ≠ 穿幫**:評估器要用 per-slot 渲染扣掉自身閉包縫,否則會叫你去修不該修的(v1 的結論「需逐條尾巴」部分來自評估器誤判;逐條尾巴仍有價值,但理由是動作表現,不是縫)。
- **weighted mesh 錨在貼身骨**(hip/head)讓靠近身體的部分不動、末梢 lag 甩動 → 縫 53→8,同時末梢幅度還能加大。
- **cv2.seamlessClone 不適合「src=dst、只想攤平邊界階梯」**:toy(左 60 / 右 180,mask 右半)結果階梯原封不動;自寫 Poisson 才有效。
- 隱藏區交界要排除前件半透明描邊帶當 Dirichlet 時,**跨 band 的引導梯度要歸零**,否則 band 把原階梯帶回來(band=3 退回原值 105)。
- **AC5(隱藏補圖階梯)未達標**:step p90 106→51,基線(天然紋理)25.5,門檻 1.5×=38。部分是交界本身與遮擋物邊緣重合(原圖本就有明暗變化)。未收斂,留下一輪。

## 下一步候選
1. AC5:hidden 區做低頻亮度/色調匹配(高通保留紋理)或擴到 sash_train/hair_main 後方件;
2. 披帛 sash_train、袖 sleeve_left 也轉 chain mesh(布料末梢甩動);
3. bridge 第三輪回來 → 單條尾巴替換 tails_mass 對應段,做 9 條獨立擺動。
