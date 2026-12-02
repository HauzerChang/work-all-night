# S4 rig_v3:披帛/寬袖骨鏈 mesh + 布料評估器 AC6 (chunk 340, 2026-12-02)

承 `s4-rig-v2-chain.md` 下一步 2(sash_train、sleeve_left 轉 chain mesh)。bridge 第三輪仍未回 → 推進 rig。

## 新工具
| 檔 | 用途 |
|---|---|
| `s4_rig_vertex_dump.js` | headless spine-webgl 逐幀輸出 slot **精確世界頂點**(region 4 角 BL/UL/UR/BR、mesh 頂點 + regionUVs) |
| `s4_rig_cloth_metric.py` | **AC6 布料閘**:位移(fk−f00)扣最小平方仿射 → 殘差 p95 = bend;根段/末梢段(沿 --axis 前後 20%)投影到末梢擺動主軸(PCA),tip_range/root_range 與循環互相關 lag。AC6 = bend ≥0.8 且 tip ≥2×root 且 lag∈[0.03,0.30] |
| `rig_v3/run.sh <tag> <spine-webgl.js> [work]` | build → PER_SLOT render → AC1–4/AC3s → vertex dump → AC6 → motion metric 一鍵 |

## AC6 校準(三次誤校準教訓 → 先校準)
| 版本 / 案例 | 預期 | 結果 |
|---|---|---|
| v0 光流版:剛體 region sash(r6) | bend≈0 | **8.18** ❌ 誤校準(暗色布料 Farneback 不穩)→ 棄光流,改精確頂點 |
| v1 頂點版:剛體 sash/sleeve region | fail | bend 0.0 → fail ✅ |
| 合成正對照(根 1px、末梢 6px 落後 0.1 週期、二次彎曲) | pass, lag≈+0.1 | v1 lag 符號反(−0.083)→ 修正;pass, lag +0.083 ✅ |
| v1 固定分量(x 或 y)量 sleeve lag | — | 根段以 x 平移為主、末梢以 y 擺 → 量不到;改投影到末梢 PCA 主軸(v2) |
限制:根/末梢若分處父骨 pivot 兩側(如 hair_main 頭頂 vs 髮尾),旋轉造成的反相會被讀成 ±0.42 lag → AC6 只用在「整件掛在 pivot 同側」的布料(sash、sleeve)。

## 輪次(AC3s 門檻 ≤60/<25;AC4 tails p95 ≤10)
| 輪 | 改動 | AC3s max/連通 | AC4 tails p95 | sash AC6 (bend/ratio/lag) | sleeve AC6 | stall / stiff_ex | 判定 |
|---|---|---|---|---|---|---|---|
| r6base | rig_v2 最終(sash/sleeve 剛體 region) | 12/3 | 9.99 | 0.0/11.0/−0.04 ❌ | 0.0/1.6/0.0 ❌ | .033/.105 | 基準 |
| r7 | sash → 3 骨鏈 mesh 錨 skirt,rot .8/1.4/2.0 | 9/3 | **10.54 ❌** | 3.83/5.7/0.083 ✅ | ❌ | .033/.103 | 末梢 25px 太大 |
| r8 | sash .6/1.0/1.4;sleeve → 2 骨鏈 mesh 錨 arm_l | 10/3 | **10.05 ❌** | 2.69/4.8/0.083 ✅ | 2.95/2.0/0.0 ❌ | .033/.097 | 袖無 lag |
| r9 | sash .4/.8/1.1;sleeve 1.5/2.2、phase .30/.42 | **11/3 ✅** | **9.93 ✅** | 2.12/4.1/0.083 ✅ | 3.54/2.06/0.042 ✅ | .033/.101 | **採用** |
| r10 | 壓力測試 2× | **101/49 ❌** | 10.74 ❌ | ✅ | ✅ | .033/.121 | 袖左緣(69,398)、披帛左(107,744)露出尾巴未補區 |
| r11 | 壓力測試 1.5× | 10/9 ✅ | 10.15 ❌ | ✅ | ✅ | .033/.111 | AC4 超(sash 進入尾巴量測框) |
AC1(0.56 / IoU 1.000)、AC2 全程 ✅。目視(`rig_v3/eval/r9/zoom_cloth_*.png`):披帛彎曲有末梢 lag、無新裂縫;手外緣白邊在 setup 就有(既有)。

## 學到的
- 剛體 region 的「末梢擺幅大」不代表像布:tip/root 比 11 但 bend=0、lag=0 —— 需要 bend + lag 兩個量才分得出布與板。
- 布料骨鏈要**錨在它真正掛的父件**(sash 錨 skirt 而非 hip):裙擺轉動時披帛頂端跟著走,接縫不增(9–11)。
- 袖子末梢動作被 arm_l 整體旋轉主導,鏈骨 phase 要比 arm_l 晚 ≥0.15 週期且幅度 ≥1.5° 才量得到 lag。
- **布料可擺幅度的上限由「後方件被擋區有沒有補」決定**:1.5× 仍無縫,2× 在袖左緣/披帛左緣露出 tails_mass 未補像素。要更大動作 → 補 tails 在袖/披帛後方的區域(CPU 外擴或 bridge)。
- AC4 尾巴量測框會吃到前方大幅擺動的披帛 → AC4 tails 宜改用 per-slot tails_mass 渲染量(下一步)。

## 下一步
1. AC4 改 per-slot 量(tails 只量 tails_mass slot),解除 1.5× 被誤擋;
2. tails_mass 在 sleeve_left / sash_train 後方的未補區補圖(r10 洞位)→ 允許 2× 布料擺動;
3. AC5(隱藏補圖階梯)仍未收斂;bridge 第三輪回來 → 單條尾巴。
