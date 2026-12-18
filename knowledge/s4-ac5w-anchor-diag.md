# AC5w ring「小島錨」:穩定化三案都是負結果 → 只加不改判的 `--pin-diag`(chunk437)

**背景**(chunk436):v84 收 sleeve 針孔 → tails_mass AC5w blob 6→66。436 的說法是「(92,349) 孔下像素是亮毛唯一色參照」。
**chunk437 補充機制**:`dring` 每個 tile 的 ring 半徑 = tile 內「到最近 V」距離 max + 18 + pad。tails 還有 16–17 個
**被本件 H 包住的 V 小島**(≤64px,前件針孔透出,v84 共 57px)。小島把附近深 H 的半徑**錨**得很小 → ring 裡只剩偏暗參照。
島移出錨後(`--ref-pin 64`),v84 怪塊 d_loc 中位 23.4 → **1.0**(大 ring 裡有亮毛)。所以閘的判讀取決於「哪裡剛好有針孔」。

## 試過的穩定化(全 quick work 重現:v83 ✅6 / v84 ❌66 / v85 ✅6)
| 案 | v83/v84/v85 tails blob | 召回代價(錯位移植,7×7) | 判定 |
|---|---|---|---|
| `--ref-pin 64`(小島不當錨也不當參照) | 4/4/4 ✅ 穩定 | 全域 tails pad48 13→11;**島區按深度分箱(同深度比非島區)20–40px 3→0、40–70px 7→0**(非島區同深度 11、6 不變) | ❌ 島區失明 |
| `--hl 0.3`(只「比參照亮」的 ΔL ×0.3) | 4/4/4 ✅ 穩定(boot_right 10→4 也是高光) | **boot_right pad48 13→2**、tails 非島區 40–70px 6→3 | ❌ |
| `--hl 0.5` | 4/**45**/4 | boot_right 13→9 | ❌ 不穩 |
| 回歸語義(V ∪ REF 版 V) | 未實作 | — | ❌ 鏈式失效:v86 以 v85 為 REF 時孔已不在任一版 V |

結論:ring 半徑放大 = 局部色域變寬 = 召回掉。小島錨是意外的靈敏度,但島區真缺陷也靠它才抓得到,沒有免費的穩定化。

## 採用:`s4_weird_fill.py --pin-diag 64`(只報告,不改判)
件 blob > gate 時,另用 pin 重算 → `blob_pin`、`anchor_sensitive`(pin 下會過 = 判讀取決於小島)、`islands_px`。過閘的件不加欄位 → JSON 與舊版 bit-exact(v83/v85 驗)。
對照(`audit_437/calib_diag.py`,v85 tails 注入 12×12):
- 離色域紫 11/11 抓到,全部 `anchor_sensitive=False`(真缺陷不被誤洗)。
- 自身遠處色移植:非島區淺層抓到 2/2 → False;**島區深 25–70px 抓到 2/2 → True**(與 v84 型假陽同訊號)。
- v84:blob 66 → blob_pin 4,`anchor_sensitive=True`(p40 同:69 → 4)。
**讀法**:`False` = 缺陷不靠小島,照判 ❌;`True` = 不能自動判,**要目視**(可能是 v84 型錨點假陽,也可能是島區真移植錯色)。
有這個欄位,chunk435 就不會誤歸成「曝光側」。

新選項 `--ref-pin/--pin-mode/--pin-enc/--hl/--hl-cap` 保留作研究用,預設 0 = 舊行為(bit-exact)。`s4_weird_pad_calib.py` 新增 `--ref-pin/--near-island/--hl`。
