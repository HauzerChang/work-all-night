# S4 (i2j) AC5g oh 偏移格網負結果 → tile 級 delta `--oh-dd 0.08`(chunk 440)

## 問題
chunk439 的 oh(方向直方圖距離)rig 級小注入只救回 2/17;懷疑是「部分覆蓋稀釋」(注入塊沒對齊 12px 格網)。

## 結果
1. **偏移格網(`s4_orient_hist --grids 0,6`/`0,4,8`)= 負結果**。n8 塊召回 45° .71→.80 但雜訊負對照 0→.02–.05、塊外 +1.2–1.8/run;
   加 `--support-q`(偏移旗標須有重疊首格網 tile 超 null p80/p90)塊外回到 +0.2–0.4,但雜訊塊仍 .02–.05(落在 REF 已旗標 tile 鄰邊的臨界 tile,margin .001–.015)。
2. **真正的限制是 delta 的 tol=12**,不是格網:注入塊常落在 REF 已旗標 tile 的 12px 內被吞掉。
   tol 0(精確 tile)→ rig 級 負 0/45、救回 **11/17** —— 但全件無害擾動(雜訊 σ1–3、blur .5/.7、jpeg 80/90、亮度 +4、γ.95、飽和 ×1.05)oh 誤紅 9/16(tol12 也 6/16)。
3. **tile 級 delta**(新旗標且同 tile `d_new − d_REF ≥ D`):
   | 規則 | n8 塊召回 90/45/30° | rig 負紅 | rig 救回 | 全件無害 oh 誤紅 |
   |---|---|---|---|---|
   | tol12(439) | .83/.68/.61 | 0/45 | 2/17 | 6/16 |
   | tol0 | .88/.71/.63 | 0/45 | 11/17 | 9/16 |
   | d .03 | .88/.71/.63 | 0/45 | 11/17 | 11/16 |
   | d .05 | .88/.68/.61 | 0/45 | 6/17 | 4/16 |
   | **d .08** | .85/.68/.59 | **0/45** | **5/17** | **1/16**(blur .7) |
   → `s4_self_delta --oh-dd 0.08` Pareto 優於 439 tol12(救回 ×2.5、全件誤紅 6→1)。仍**只報告**。

## 旁證(重要):tier-1 AC5g 本身對全件無害擾動脆
v85 tails AC5g 0 餘裕(rate .094 vs lim .102,群 2)→ 全件雜訊 σ1–3 / blur .5 / jpeg80 有 **7/16 翻紅**(rate .101–.118)。
bridge 第三輪若把 tails 重匯出(輕微顆粒/重採樣),AC5g ❌ 很可能是假紅 → 先跑 `s4_self_delta --oh-dd 0.08`(REF=v85)+ 目視再裁定。

## 用法
```
python tools/mesh_gen/s4_orient_hist.py <layers> <bc> --all-tiles --json NEW_OH.json
python tools/mesh_gen/s4_self_delta.py REF_OG.json NEW_OG.json --oh REF_OH.json NEW_OH.json --oh-dd 0.08
```
REF/NEW 都要同一 bc 遮罩、REF oh 要 `--all-tiles`(v85:`chunk60/audit_440/oh_v85_all.json`,flag_tiles 與 439 `oh_v85.json` 相同)。
不給 `--grids/--support-q/--all-tiles/--oh-dd` → 439 bit-exact。
