# S4 (i2k) tier-1 AC5g 相對 REF 裁定 `s4_ac5g_rel.py`(chunk 441)

## 問題
v85 tails AC5g 0 餘裕(14/149 vs lim .102)→ 全件無害重匯出(雜訊/blur/jpeg/resize/調色)就翻紅。chunk440 量 7/16;本輪擴到 35 例 **abs 假紅 21/35**(resize90/95、mixed、jpeg85、noise 幾乎全紅)。
→ 絕對 rate 閘在 0 餘裕時,對 n1–3 小注入的「召回」與雜訊不可分。

## 規則(相對 REF,逐件、逐 tile)
excess = NEW 旗標 tile 中(REF 同 tile 非 'ok')或 `Δθ_NEW − Δθ_REF ≥ 12°`;件 rel 紅 = `|excess| ≥ 3`。REF 無該件 → 退回 abs。
(G=最大群 條件在 K3 下多餘;D5–12 × K3–4 是平台。)

## 校準(tails_mass,REF=v85,v85 bc 遮罩)
| 類 | abs(tier-1) | rel D12 K3 |
|---|---|---|
| 全件無害擾動(train 16 + hold-out 19) | **21/35 假紅** | **0/35** |
| rig 級雜訊/原樣 n1–3/n8(95) | 2/95 | 0/95 |
| 歷史 v71 / v73 | ❌ / ❌ | ❌(excess 32)/ ❌(14) |
| v74(= v85 內容) | ✅ | ✅ |
| band 注入 n8(30) | 29/30 | 26/30 |
| band 注入 n5 hold-out(15) | 14/15 | 11/15 |
| band 注入 n1–3(75) | 28/75 | 13/75 |
| 合計正對照 | 71/120 | 50/120 |

boot_right(13 可判 tile):全件擾動 abs 4/17 → rel 0/17,但小注入 abs 6/12 → rel 0/12;σ2–3 全件雜訊在同一 tile (288,612/624) 也給 excess 2 → **小件不可分,K3 保守**(已登記盲點)。

## 用法 / 定位(只報告,不進 all4 判定)
```
bash tools/mesh_gen/s4_ac5g_gate.sh <layers> <W> <out.json> tools/mesh_gen/s4_data/chunk60/audit_441/ac5g_v85_dump.json
# 另產 <out>_dump.json、<out>_rel.json;<out>.json 與舊版 bit-exact
```
bridge 第三輪:AC5g abs ❌ 而 rel ✅ → 歸類「全件重匯出假紅」(再目視);rel ❌ → 看 `excess` 座標目視。前提:NEW 與 REF 用同一 bc 遮罩格網(遮罩若變,新 tile 視為 excess = 保守)。
