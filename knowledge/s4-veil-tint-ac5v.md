# S4 知識:AC5v 紗罩色調閘(veil tint)與紗袖下 H 對比回復(chunk390)

## 問題
半透明畫風蓋件(sleeve_left 紗袖:α=255 但畫面透出底下毛)蓋住的隱藏補料 H,若取到「透過紗看的原圖」,動作露出時會像蒙一層白紗。
AC5x 對 sheer 豁免(原圖 = 透出的本件,不算擬態),所以此類錯先前無閘。

## 結論(量化)
- **紗罩的可分訊號是「同 L 帶下的對比壓縮」,不是色相/色度**。tails_mass 天然 V 的色度隨 L 帶變化大(粉尖 vs 白毛),Δb/Δch 正對照召回 0.08–0.4 且非單調 → 不可用。
- 必須 **L 帶匹配**:不匹配時紗袖下 H(L 中位 62)的 sd 反而高於全件 V(L 中位 33),因為亮毛本身對比大。
- null 必須是 **空間相鄰群**:H 群本身是空間連續的,隨機抽 V tile 的 null 太緊(天然相鄰群 FP 0.25–0.35)。

## 閘(`tools/mesh_gen/s4_veil_tint.py`)
T16 tile;sd = 5×5 局部 L 標準差中位;每 tile 對同件 V tile(|ΔL|≤8,≥8 個,排除自身)取 r_sd = sd / median(sd_ref)。
曝光 H tile 分 sheer / other 兩群;群 median r_sd < 天然 V 空間相鄰同數量群的 p5 → veil。≥10 tile 才判。
校準(tails_mass):合成紗罩 lab·(1−t)+g·t(g = L88 a2 b−6)t0.1 召回 0.73–0.78、t≥0.2 1.0;天然相鄰群 FP 0.025–0.05。
v51:sheer 0.888 vs p5 0.875(貼線)→ v52 0.999。

## 修法(`tools/mesh_gen/s4_veil_restore.py`)
只在 H∩曝光∩sheer 內 L' = LP_σ2 + k·HF,k 二分使群 r_sd = 1.0(天然中位),距遮罩邊 feather 6px 漸變;a/b、α 不動。
**陷阱**:放大 HF 會把原本低於偵測門檻的潛伏 patch 接縫推過 AC5L(v52 r2:y≈438 橫向 25px)。
→ 對比放大後**一定要重跑 AC5L/AC5b**,並接 `s4_long_line` 線遮罩 + `s4_seam_soften` poisson(grow 6、cut 3)。
通則:任何「加強細節/對比」類修補都會揭露潛伏接縫,接縫閘要放在增強之後。

## 限制
- 只量對比;紗罩若同時帶色(彩色紗)且對比沒壓縮,本閘看不到。
- 四支現有動畫中紗袖擺幅小,回復的 16k px 多數仍被蓋住 → 目前畫面影響小(動作幀差 >8 ≤61px)。

## chunk391 (s):推廣到暗色小件 —— c4 L-lift + AC5v_t8
- **第 4 種評估器 miscalibration**:暗件(boot_right V L p99≈10)疊紗罩 t≥0.2 → L 抬到 ≈21+,|ΔL|≤8 找不到 V 參照 → `rel()` 把 tile **靜默丟掉** → 校準召回 t0.1 1.0 / t≥0.2 **0.0**(非單調)。教訓:**以「同帶參照」比對的閘,若擾動會把樣本推出參照帶,必須把「出帶」本身計為訊號,不能當缺值略過**;且校準要掃到強擾動,非單調召回 = 盲區警報。
- **c4 修法**:`lift_frac` = 群內「L > 同件 V p99 L + 3 且無 ≥8 同帶參照」tile 比例,> 0.25 → veil(與 r_sd 判據 OR)。boot_right 召回 t0.1–0.5 全 1.0、天然空間相鄰群 FP 0–0.025;v52 boot_right lift 0.05。tails(T16)結果逐值不變。
- **端到端正對照**(v52 layers 複本,boot_right 曝光 H 5046px 疊紗罩):T16 根本不判 boot_right(H tile <10);T8 min5 lift 0.538(t0.15)/0.981(t0.3)→ veil。**r_sd 反而上升 1.25/1.52**(移入較亮 L 帶,參照天然對比更高)→ 只靠 r_sd 會漏。
- AC5w(色域怪補料)同樣抓到(blob 148/1394)→ AC5v_t8 是**冗餘、獨立**的偵測器(對比/亮度抬升 vs 色域),非新盲區;AC5p 抓不到。
- **負結果**:T8 min-tiles 3 → skirt sheer(0.444<p5 0.541,空間 FP 0.15)、leg_right other(0.394<0.654)被判 veil;目視 = 天然平滑布邊帶/絲襪皮膚,lift 0 → 3-tile 群 r_sd 混淆「平滑」與「紗罩」。定版 **T8、min-tiles 5**(群 5 tile = 320px)。
- 一鍵:`rig_v52/all4.sh` 末行 AC5v_t8(+12 秒)。
