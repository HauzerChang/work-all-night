# S4 — census foreign「緣帶」塊改色推廣 + 內部點中位數(chunk 412,rig_v67)

## 背景
chunk411 證明縫隙墊料孤島要「保 α、改成曝光幀底下件合成色」。(i6) 把同法推廣到 census `foreign` 剩餘大塊(不一定是獨立連通件)。

## 工具
- `s4_island_recolor.py` 新 `--mask-npz <census_mask_dir>/<part>.npz [--mask-key foreign]`:島 = census mask ∩ `--bbox`(畫布座標)∩ α≥128;
  AA 環只取 α 1–127 鄰點。`--gstep`:G 座標碼步長(bbox 高 >33 用 4、>55 用 3;code overflow 有 assert)。tag/apply/eval 三模式不變。
- `s4_foreign_median.py`(新):件內部(距 α 邊界 ≥ min-dt)foreign 點 → 本件非 foreign/非 baked 鄰點 Lab 中位數。
- 候選排序:`audit_412/foreign_blobs_v66.json`(foreign 3×3 合併連通塊,依曝光加權 fw 排序,附平均 dt)。

## 分類規則(本 chunk 實證)
| 類型 | 判別 | 正確修法 |
|---|---|---|
| 縫隙墊料/緣帶(dt ≲ 3)且曝光時底下件不透明 | apply 有樣本比 ≥ 0.5 | 改成底下件合成色(gmed) |
| 緣帶但底下件常不墊 / 底材隨動畫劇變 | 有樣本比 < 0.5,或 pred_dE 某動畫比原本更差 | 不改(skirt [235,360]:Arm pred 41 > 原 32) |
| **被 AC5t_r 監看的件(tails_mass)緣帶** | 改成底下色 = 偏離本件色票 → texture gate flag 升 | 不改(r3:Idle 0.093→0.102) |
| 內部 foreign(dt ≥ 5) | census pal_thr 很小(tails 4.2/255 Lab),多為「略出色票」 | 中位數只改 ΔE~3 → 中性,不值得冒 AC5o 風險 |

## 結果
- leg_left 緣條 [187,483,8,55] 65px:曝光 ΔE vs 底下合成 34.3 → **16.2**(Arm 29→12.3、Swish 45.9→25.8)。
- boot_left 緣點 [238,631,8,68] 30px:16.3 → **10.9**。
- AC5t_r 四動畫逐值不變(.093/.077/.064/.045);α 逐位元不變 → 動畫破洞 0;島 setup 被前件 α≥250 蓋 → setup 合成 0px。

## 教訓
- census `foreign` 與「露出時看起來錯」不等價:改成底下色後 foreign 計數反而**升**(不在本件色票),所以改色類修補的指標要用 eval(ΔE vs 底下合成),不要用 census foreign。
- census foreign 全件 796 → 723、ghost 239 不變(`audit_412/census_v67.json`)。
- tails 曝光區裡目視明顯的「粉毛上黑塊」是 **hair_main 邊緣半透明暗齒**(slot 歸屬查得),不是 tails 的 foreign —— 新候選 (i7)。
