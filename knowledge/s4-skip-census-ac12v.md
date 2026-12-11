# S4:其餘閘 skip/noref 普查 + AC12v 參照缺席(chunk394,第 7 次「參照缺席 → 略過」)

## 普查(rig_v53 真資料;三閘 json 新增 skip 計數,舊鍵值逐值不變)
| 閘 | 略過點 | v53 計數 | 判定 |
|---|---|---|---|
| AC12v(`s4_gap_band`) | colour_test:P 帶外 6–24px V <20 或 C 旁可見 <20 → `None` 帶靜默丟 | **2 帶 / 356px**(skirt\|tails_mass 110、hair_front_right\|earrings 246 = earrings 全部可見區) | 盲區 → 本次修 |
| AC5b(`s4_lp_step`) | tile 曝光 <60px 不判;件 V<300 整件略過 | **untiled 6235px(總曝光 ~12%)**;earrings 整件略過(V 246、曝光 173);fox_ears/hair_front_left/hair_main 全部曝光都在小 tile | 未掃擾動 → 下一步 |
| AC5v T16 / T8 | 件 V tile <20 整件略過;群 <min_tiles 不判;rel() 同 L±8 參照 <8 的 tile 丟(L>p99+3 者 c4 lift 接手) | T16:boot_right 整件略過(T8 有判)、tails sheer 2 tile unlifted;T8:choker 略過、unjudged 11 tile、boot lifted 3 | 量小;unlifted「中段 L 空隙」理論盲區未測 |

## AC12v 盲區(遮蔽掃描 `s4_gap_band_noref_audit.py`)
正對照 = `--calib` 同法(C 輪廓內側挖 ~40px 帶給下層 P,35 注入);再把 P 可見限縮到帶外 keep px(模擬 P 被他件蓋)。
- 舊召回:keep ∞/24/12 → 0.97;keep 6 → **0.29**;keep 0 → **0.20**(非單調 = 同型盲區)。
- `--fallback wide`:tier1 = P V 擴到 6–64px;tier2 = P alpha(含 H)。keep 0/6 召回 0.91–0.94。
- 環隙掃描(P V 只剩 inner–64px 環):tier1 召回 0.20 → **0.94**(inner 24/40);pair 隔離天然 FP 3 → 4(24)→ 7/18(40)= 參照越遠越不代表 P(記為已知限制)。
- **tier2 不可判**:合成(H=原 P 色或模糊)召回 0.83–0.86 是樂觀;端到端把 earrings 可見帶全換成最近髮色 → vote **0.617** 抓不到 —— earrings 的 H 本來就由周邊(=髮)補出,參照被 C 污染。→ tier2 **只報告不判閘**(`t2_report`,門檻 0.75)。
- 端到端 skirt\|tails 帶整條換裙色:none 盲、wide tier1 vote 0.709 ❌ 抓到;換 60%(59px)vote 0.568 不抓(且 <60px 閘本就放行)。

## 真資料
兩條 noref 帶目視皆天然(earrings 帶 = 真耳墜金飾紅穗;tails 帶 = 裙左緣外真毛)。wide:skirt\|tails tier1 0.587、earrings tier2 0.626 → 皆不像 C。→ **AC12v_wide** 進 `rig_v53/all4.sh`,229 項 0 回歸,不換 rig 版。

## 通則補充
參照缺席稽核的終點不一定是「補參照」:若退路參照本身由被檢對象(C)衍生(補圖 H 由周邊生成),退路**不可判**,應降為報告而非放行或判死。
