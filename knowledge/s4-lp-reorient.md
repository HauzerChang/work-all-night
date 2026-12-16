# S4 — LP 尺度毛流方向修正 `--lp-L` + 相干守門 `--coh-guard`(chunk 423,(i2e))

## 問題
chunk422 `s4_hf_reorient` 只改 HF(LP σ2.5 保留)→ tails AC5g 只能 44→27:剩下的方向錯在 **LP 尺度**(補料自帶亮帶方向),
HF 改向後與保留的 LP 交叉 → AC5o 相干崩,只好 `--lp-guard` 把這些像素整個跳過(目標 3264px 只動 ~1100)。

## 做法(`tools/mesh_gen/s4_hf_reorient.py` 新參數,預設 0 = 舊行為逐位元同)
- `--lp-L N [--lp-iters k --lp-mix m]`:LP 也沿本件 V 期望毛流做 LIC(同 HF 的 LIC、只取件內樣本),**只在目標內**替換。
  只平滑、不搬塊 → 亮帶被拉成順向,色均值大致保留(負對照 dLP 中位 2.0)。LP 順向後就不需要 `--lp-guard`。
- `--coh-guard thr [--cg-pad p --cg-iters n]`:修後在 12px 格(同 AC5o 格)量結構張量相干(`s4_tex_coh.coherence`),
  原 ≥thr、修後 <thr 的 tile → 撤回該 tile(±pad)內目標、重算;thr 用該件 AC5o 門檻(tails 0.417)。
  pad 12 撤太多(AC5g 只到 22);**pad 0** 最佳(殘留 3 個不收斂 tile 在目標外 = 邊界效應,AC5o +1 仍 ✅)。

## 校準(合成真值,`chunk60/audit_423/calib.sh`、`synth.py --band`)
chunk422 的合成只旋轉 HF;LP 尺度錯要另造:**`--band 8`** = 旋轉 `bgr − G_σ8`(中頻+HF),保留 σ8 底色。
(`--full` 整塊旋轉 ΔLP 72、還把 AC5g null 門檻 34→73 撐大 → 不合理,棄用。)
最終參數 `--L 10 --gmax 6 --erefine 2 --aclip 1.3 --aneg 0.6 --lp-L 16 --coh-guard 0.417 --cg-pad 0 --cg-iters 5`:
| 案 | AC5g 合成區旗標 pre → fix | θ 誤差中位(對真值) | θ>30° 比例 |
|---|---|---|---|
| band8 旋轉 90° | 17 → **2** | 68.8 → 7.6° | 0.85 → 0.06 |
| band8 旋轉 45° | 17 → 0 | 33.3 → 9.4° | 0.59 → 0.06 |
| band6 旋轉 90° | 20 → 1 | 66.9 → 6.9° | |
| HF-only 旋轉 90°(422 案) | 14 → 0 | 27.2 → 5.8° | |
| 負對照(未旋轉) | 0 → 0 | 0 → 3.5° | (dLP 2.0、HF 相關 0.78、能量 0.90) |
對照:422 參數(HF-only + lp-guard)在 band8 只能 17→9、θ>30° 0.32。

## 實案 sweep(v73 tails,目標 = AC5g 27 旗標 tile ∩ front ∩ exposed = 3264px)
| 變體 | 動 px | AC5g(lim .102, grp≤3) | AC5o(rate≤.10, grp≤5) |
|---|---|---|---|
| 422 參數(lp-guard)| 1052 | 25 / .154 | 18 ✅ |
| + lp-L 10(guard 留) | 1266 | 22 | 17 ✅ |
| 無 guard + lp-L 10/16 | ~3240 | 14 / 11 ✅ | 24 / 21 **grp 6 ❌** |
| lp-L 16 + coh-guard pad 12 | 1516 | 22 | 16 ✅ |
| **lp-L 16 + coh-guard pad 0** | 2746 | **15 / .094 / grp 2 ✅** | **18 / .076 / grp 4 ✅** |
| + lp-iters 2 | 2846 | 15 | 18 ✅ 但新暗/亮像素 11/15 → 不採 |

## 教訓
1. **合成案要對準真實失效的頻帶**:HF-only 合成讓 422 誤以為「方向」已解,實案只降到 27;band 合成才暴露 LP 尺度問題。
   整塊旋轉又太誇張(改了色、撐大 null)。以後新增修法先問「真實錯在哪個 σ 帶」。
2. 方向修補的副作用在**目標邊界**(修好區 vs 鄰區方向階梯 → ρ4 相干下降,新 low tile 一半在目標外)。
   像素級守門(lp-guard)太粗;tile 級相干回退(coh-guard)精準得多(動 2746 vs 1052 px,兩閘同過)。
3. coh-guard 與 AC5o 同判據 → 是守門不是目標;目標指標(AC5g)與真值 θ 另量,避免 422 教訓 1 的循環。
