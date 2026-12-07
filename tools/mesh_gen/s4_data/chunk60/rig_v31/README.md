# rig_v31(chunk368)— 袖面碎斑閘 AC12s + Σslip 回歸 AC11r + 左臂碎塊/針孔修補

基底 `rig_v30/cfg_final.json`;layers = `rig_v30/layers_final` + `build.sh`(`s4_speck_fill.py`,重產位元相同);cfg 另改 Head_Tilt hair_main chain 末段 phase 0.20→0.25。

## 缺陷(目視 → 量化)
chunk359 lab 改歸把左臂整條搬進 sleeve_left,但偏藍紫的小碎塊(13 塊/123 px)留在上層 hair_main,sleeve_left 對應處是 α=0 封閉針孔(另 80 px 被 hair_main 本體蓋住)。
setup 兩者對齊 → 看不出;手臂一擺(Arm_Sway f04/f06/f12/f18,也見於 Idle/HT/Swish 小幅)針孔露出下層 hair_under2 薰衣草色、碎塊浮在臂上 = **藍/白斑**。既有閘(AC5h/AC9c/AC12d/AC13f)全看不到(亮色、小、非新孔)。

## 新閘
- **AC12s**(`s4_arm_speck.py --layers`):層級 ISL(hair_main <60px 小島與袖足跡 close7 ∪ <120px 封閉孔重疊 ≥50%)+ HH(袖封閉針孔 <60px 且 setup 全被上層蓋住)≤ 0。
  渲染數(每幀可見針孔 − setup 可見針孔 + 浮臂碎塊)只報告:袖褶設計透空(setup 就看得到的 179 px 孔)變形時面積起伏 ±50,不適合當門檻。
  校準:v30 ISL 123 / HH 167 ❌(目視正對照);修後 0/0 + 目視斑消失。⚠️ 層級閘與修法同規則(循環),獨立證據是渲染目視(`eval/cmp_arm_speck_v30_v31_Arm_Sway.png`)。
- **AC11r**(`s4_slip_regress.py`):對 REF 每層對 cont_slip_max,cand ≥0.3 且 > ref + max(0.15, 25%·ref) → regress。
  正對照 v28 vs v27 head|earrings(HT 0.209→1.075、Idle 0.131→0.641,四動畫皆抓到,AC11c 計數當時全 pass);負對照 v29/v28、v30/v29 共 8 組皆 0。

## 輪次
| 輪 | 內容 | AC12s ISL/HH | 渲染 Arm max(setup speck) | 其他 | 結果 |
|---|---|---|---|---|---|
| v30 | REF | 123/167 ❌ | 240(30) | — | — |
| r1 | speck_fill:小島足跡 close7 搬入袖、setup 被蓋針孔 Telea | 54/0 ❌ | 128(54) | 同 v30 | 9×9 碎塊坐在 54px 針孔上 close7 補不起來 → 針孔被補、碎塊反而浮在補好的袖上 |
| r2 | + 足跡併入 <120px 封閉孔(`--foot-holes 120`) | **0/0 ✅** | 78(0) | 目視藍白斑消失;AC12d sleeve Arm 1→10、hand_left 15→24(門檻 40) | layers 定案 |
| r3 | + 隱藏區去暗斑(`s4_hidden_despeckle.py` tails/sleeve ROI) | 0/0 | 78 | 只改 15 px;孤立暗點 Δ(vs setup)Arm 23→23 不變 | 棄(無量測收益;剩餘暗點是 setup 也有的蕾絲/髮紋) |
| r4 | r2 + HT hair_main chain 末段 phase 0.20→0.25 | 0/0 | — | **AC6v2 HT lag 0.027→0.032 ✅**、stiffness 0.255→0.232;AC9c 新塊 max 5px(≤80) | **final** |

r2 後 HT AC6v2 ❌ 查因:v31 hair_main 244 頂點在 v30 全有且逐幀位移差 **0.0**;被搬走的 14 個碎塊頂點改變了 tip band 百分位切點(559.5→568.2)→ lag 0.033→0.027。
= v30 的 0.033 是碎塊撐起來的,真值本就臨界 → 用 r4 改動畫參數修(非改閘)。

final:四動畫既有閘與 v30 相同(差異只在 hair_main AC6v2 數值、AC5h zone ±10px、AC13f mean ±0.1、AC12d 上述);AC12s ✅、AC11r ✅(Σslip 與 v30 同)、AC9c ✅、錨稽核 24/0、AC11c(nat) 0/0/0/0、AC12n 0;setup 與 v30 差 7 px(max 1)。

## 附帶結論:AC12n 擴全身(下一步 2c)= 負結果
`s4_neck_dark.py --roi 0,0,460,898 --slots <全部>` v30:Idle/HT/Arm/Swish max 145/153/284/259。逐塊目視:rest_tails_r(右手後暗背景)、rest_sleeve_r/rest_torso(吊牌暗繩/暗紅布)、
tails_mass(手下陰影帶在隱藏區的延續、臂與腿間黑縫延續)、hair_main 下粉尾上的暗髮殘影(模稜)—— **沒有明確的「被帶出的隱藏暗」**,多為既有暗結構的延續。
試了「外環亮度」與「同件外環亮度」兩種鑑別(`s4_dark_carry.py --ring`,預設關):前者天然例外環反而較亮(鄰接移動前件)、後者手下陰影帶 77–84 vs 天然 ≤70 間隔太窄 → 不併入閘。

一鍵:`bash tools/mesh_gen/s4_data/chunk60/rig_v30/all4.sh final <rt> /tmp/w30 /tmp/w29`(REF;需先 v28→v29)→ `bash tools/mesh_gen/s4_data/chunk60/rig_v31/all4.sh final <rt> /tmp/w31 /tmp/w30`(需 `NODE_PATH=$(npm root -g)`)。
