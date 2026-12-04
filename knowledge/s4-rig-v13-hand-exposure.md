# S4 rig_v13 — 前件擺開曝光區的「整區」補圖與 AC5h(chunk 350)

## 問題
Arm_Sway 左手擺 38px,手下 tails_mass 隱藏區露出:(1) **手形肉色糊塊**(早期補圖把手本身留在尾巴層再 TELEA 糊);
(2) **白色透底邊**(手緣下尾巴 α=0 裂縫,v12 每幀最多 91 BG px);(3) **淡 α 輪廓線**(α 192–250 的淺凹陷,合成到底色上成亮線)。
AC5t 以 16px tile、整件比例判 → 被稀釋而 pass(全件 113 tile 只 12 flag)。

## AC5h(`s4_zone_gate.py`)
- zone = exposed(該動畫實際被看見的隱藏像素)∩ dilate(前件 α≥128, 12) ∩ α≥128。
- Er(高頻能量/可見區)、line(5px top/black-hat>40 比例)、fgn(Lab 到可見區 k-means8 > p98 比例):
  **門檻取「同形狀平移到可見區 60 處」的負對照分佈**(Er p5、line/fgn p95)—— 比固定門檻穩,且自動適應 zone 大小。
- hole = close_k(5) − α > 20 的 px ≤ 5。**k=11 會把手/腿間天然 BG 楔也算洞**(見下 r6 教訓)。
- 校準:TELEA 30/30 Er fail;注入亮框+暗碎 30/30 line fail;原圖負對照 30/30 pass。v12 tails:Er 0.805(門檻 0.94)、hole 281 → fail ✓。

## 補法(`s4_patch_fill.py` 新參數)
| 參數 | 作用 | 教訓 |
|---|---|---|
| `--target_mask` | 目標 = 外部遮罩 ∩ hidden | tile 目標太粗 |
| `--src_box` | patch 來源限框(左側毛區) | 不限 → 搬來手/腿間暗楔與袖口橘線 |
| `--src_clean T` | 來源排除前件 α>T | 暗楔在 setup 是可見的(前件 α=0),此法無效 |
| `--ring N` | 前件不透明區外緣 N px 的後件可見像素也補 | 手 α 二值,切件亮框落在尾巴可見側 |
| `--zone_alpha R` + `--zone_alpha_k K` | zone 外擴 R 內 α 凹陷(close_K − α>8)補到 close 值 | K=11 封掉天然 BG 楔 → Tail_Swish 大擺幅時楔滑出變「真縫」AC3s_c 17→188;K=5 只補細裂 → 20 |
- Criminisi(em 0)+ Poisson + win 120 最佳;EM 1–4 次一律糊(Er 0.45–0.53 < 0.94)。

## 結果(final vs v12)
- AC5h Arm_Sway fail→**pass**(Er 1.144、hole 0);Idle/Swish/Head_Tilt pass。手下 BG px 每幀 max 91→0。
- 合成畫面「封閉透底 px」三動畫均下降(Arm_Sway mean 2513→2423)。
- AC9r(per-slot 封閉孔 ≤800)數值上升(Idle 269→309、Swish 215→402,仍 ≤ 門檻):補細裂把連外大洞切成多個小封閉洞 → **指標碎片化假象**,合成透底實際減少。
- 其他閘(AC3s_c、AC6v2、AC8、AC11h/v/c、AC10t)與 v12 相同。

## 未解
- 手上方袖口(sleeve_left 下)仍有暗碎片 → 下一步以 `--front sleeve_left` 套同流程。
- AC9r 應改量「合成畫面透底」或對連外洞分開計,避免碎片化假象。
