# S4 — 閘參照飢餓:孤立 V 像素縮小 ring 半徑(chunk 429,(i2d3))

## 問題
chunk428 V/H 細縫重歸屬(rig_v77 候選)後全閘 **AC5w 12→41、AC5w_p40 34→438、AC5p_knn 439→615** 回歸,都在 tails_mass,但 **tails 層 RGB 逐位元沒變**(只有 skirt/hair_front 改)。

## 診斷(quick 四動畫重現,`/tmp/q76` 曝光快取可共用:只改 H 色時 α/曝光不變)
1. **AC5w (241–260,337–375)**:v76 在該區有 **104 個 tails V 像素** = skirt 縫透出的暗線稿色 (≈(30,21,37));重歸屬後只剩 **3 個**(skirt 的 3px α=0 封閉針孔 (250,372))。
   `s4_weird_fill.dring` 的 tile 半徑 = tile 內 H 距 V 最大值 + 18 + pad → **附近有 1 個孤立 V,半徑就縮到 ~60px、參照只剩那 3 個暗像素**;
   H 塗抹(灰紫/棕)與暗線稿色距 >12 → 怪塊 438。
2. **AC5p_knn (171–228,257–300)**:該區 α/曝光/RGB 全不變;tile 距 V 90–128px,ring 半徑 ~170px 伸到 skirt 縫 → knn 60 近色參照換了一批(E≈14),
   原本邊緣 tile ratio 跨過 k=.5 → 新平 tile 把舊塊連成 615。
3. **skirt AC5p_knn rate**:skirt 成為縫 owner → 曝光 tile 9→**10**,觸發 `tiles≥10 才判 rate ≤6%` 規則 → 原有 3 平 tile(v76 就有)變 FAIL。

**通則:改一件的 α(歸屬)會改變別件的 V 集合 → 所有 ring/knn 參照閘的參照跟著動。回歸可能完全來自參照,不是像素。**(延伸 chunk428 教訓 5)

## 修法與輪次
| 輪 | 做法 | 結果 | 判 |
|---|---|---|---|
| r1 | `s4_mimic_fill` TELEA(怪塊外擴 3) | p40 438→316 | ❌(周邊 H 也暗;抹平) |
| r2 | 新 `s4_weird_recolor.py` 色域投影,環 60px | V_ref **3 px** → 拉成 3 色;AC5L 新 36 | ❌ |
| r3 | 同上環 100px | 我的 dV 中位 5.4 但閘 403 —— 參照集合跟閘不同 | ❌ |
| r4 | `--gate-ring 40`(複製 dring 每 tile 半徑) | AC5w 32 ✅,但目視**整塊被拉暗**(向那 3 個暗像素投影) | ✗ 否決(過閘≠變好) |
| **r5** | 新 `s4_pinhole_reown.py`:skirt 封閉針孔 3px 歸 skirt(畫到 skirt 為止的合成色) | **AC5w 10、p40 25**(v76 12/34),**完全不用改色**;setup 0px | ✅ |
| r6 | AC5p_knn:`s4_hf_inject` 預設 → 大塊 src null;`--split 16` 644;`+--ow 20` 644;**`--gain 1.6` 限塊區** | 615→**439**(= v76 位置/值) | ✅ |
| r7 | skirt 平 tile:`s4_hf_inject --split 12`(gain 1) | 3→0 flat tile、dLab 1–2 | ✅ |

quick(v76 遮罩):AC5t_r .104/.096/.079/.056(v76 .098/.080/.065/.046;gate .118 —— gain 1.6 HF 讓 HT/Arm crack +16/+21 tile,餘裕 .022)、AC5g ✅ .092、AC5r ✅、AC5h_pool ✅ .582/.661(逐件只剩 hfr)、AC5o/AC5b/AC5L ✅。

## 教訓
1. **先找參照為什麼變,再決定改不改像素**:3px 針孔 = 參照飢餓的根;補針孔(美術上也是該補的線稿洞)比任何改色都乾淨。
2. **色域投影對參照飢餓區是作弊工具**:只要參照被少數錯誤像素主導,投影就把整塊拉向錯色。r4 過閘但目視否決 —— 必須目視。
3. `s4_hf_inject` 對深 H(距 V ~100px)要 gain >1:knn 參照取的是 ring 內近色最紋理化的 V,全域 Eref 選來源偏平。
4. 閘的 tile 數門檻(`tiles≥10` 才判 rate)會因歸屬改變而翻轉 —— 小件回歸先看 tiles 數有沒有跨門檻。

## 全閘結果
- r7(針孔 + 兩處 HF 注入):AC5w/AC5p_knn 回歸消失,但 **AC12g/AC12g_r 四動畫 5px>4** = chunk428 hfr crack_reown 在 (322–324,183–184) 留的 head/hfr 碎塊(chunk428 r6 把它誤歸因給 `--clean-behind`)。
- r8:那 4 位置 head/hfr 還原 v76(`rig_v78/revert_px.py`)→ **379 項 0 回歸、AC1m 4/4 → rig_v78 final**。
- 教訓 5:全閘回歸要逐項追到「哪一步造成」,別沿用上一輪歸因 —— 用 `s4_foreign_island --dry` 單動畫 ~5 秒即可驗。
