# S4 — hair_main 底緣碎屑孤島 + 外緣亮暈邊去污(chunk 413)

## 問題
chunk412 發現 tails 曝光區「粉毛上的黑塊」= **hair_main 底緣不透明碎屑孤島**(切圖殘渣):
hair_main(α 二值)7 個 8 連通塊,其中 3 個小島 #4/#5/#6(6/17/2 px,canvas (40–63,320–330),BGR≈[35,25,53] 暗紅黑)
在 Idle/HT/Arm 浮在 tails 粉毛上成黑點(`audit_413/hair_main_debris_b67_sheet.png`)。
同時 hair_main 外緣有 1px **亮色 matte 暈邊**(原圖髮與背後粉白毛的混色),動畫中移到別的底上浮成灰白輪廓線。

## 結果
| 輪 | 內容 | 指標 | 判定 |
|---|---|---|---|
| r1 | 3 島清 α(25px) | 動畫破洞 35/49/72/263 px·幀 | ❌ 島 = 口袋墊料(某些幀島下是背景口袋) |
| r1h | 只清不造洞的 10px(s4_hole_restore 還原 15) | 破洞仍 48/94/96/150(雙線性取樣鄰接改變) | ❌ |
| r2 | `s4_island_recolor.py --mask-npz`(島 mask)gmed 改色,α 不動 | 島曝光 ΔE vs 底下合成 65.1→**42.5**(Idle 79→41、HT 70→41、Arm 79→44;Swish 30→44 ↑);破洞 0;AC5t_r 不變 | ✅(eqw/median 同 ~42.7,底材隨幀變,靜態色上限) |
| r4 | + `s4_fringe_decontam.py`(win7,dl25,全件 247px) | AC5h light 127→92,dark 192→211 ↑ | 中性偏負 |
| **r5** | + decontam `--win 5 --inner-max 3 --dl 25`(202px) | AC5h light 127→**98**、dark 192→196 | ✅ 採用 |
| r6 | 同 r5 但 clampL(只降 L 保 ab) | 97/196 | ≈ r5 |
| r7 | win7 inner-max3 dl15 | 78/209(dark ↑17) | ❌ |

| 全閘(r5 = 舊 v68) | r2 + r5 vs v67 | **AC1b/AC1bo/AC1f 四動畫 ❌**:島 #5 與 hair_main 底緣暈邊 **在 setup 是最上層可見**(222/227 改動像素),改色 = setup 偏離原圖 | ❌ 不採(`audit_413/gate_table_v67_r5_rejected.json`) |
| **r9** | `s4_island_reassign.py`:3 島 RGB 寫進 tails_mass 同位置(tails 該處 α 全 255)、hair_main 清 α | setup 合成 **逐位元同(0px)**;AC5t_r 不變;s4_hole_restore 報 35/49/72/263 px·幀,但 `s4_debris_hole_check.py` 足跡外 **0** = 全是「島原本懸浮在白色背景口袋上」被移除(`cmp_reassign_b67_r9.png`) | quick ✅ → rig_v68 候選 |
| 全閘 v68 | r9 vs v67 | **6 回歸**:AC3p HT core 138→148、AC3d Arm worst_inc 58 / Swish 28、AC14u hair_under Swish 4319→4734、AC14d —— 碎屑在動畫中塞住髮\|尾背景口袋(原圖口袋 = 暗背景,暗碎屑 ≈ 原圖觀感),移走 = 口袋變大 | ❌ 不出版,final 仍 v67 |

## 關鍵:改色 vs 改歸屬
- 「碎屑」在 setup 其實可見且 = 原圖(粉毛上的暗斑),只是被切進 hair_main → 動畫時跟頭髮走、離開毛面懸浮。
  正解不是改色(破 setup 保真)也不是清 α(破洞判定),而是**改歸屬到它視覺上屬於的件**(底下全墊的 tails_mass):setup 0px、動畫跟毛走。
- `s4_hole_restore` 的「破洞」對碎屑移除會誤報:要以島渲染足跡(tag 渲染 slot 差)排除 → `s4_debris_hole_check.py`。
- 外緣亮暈邊(r5)同樣 setup 可見 → 不能在 layer 上去污;若要處理需「setup 時不顯示、動畫時才顯示」的幀相依手段(A 類,未做)。

## 新評估器 AC5h(`tools/mesh_gen/s4_halo_gate.py`,報告)
渲染幀上 slot α 邊帶(slot α∈[64,250)、合成 α≥250)沿 α 梯度法向取內 2px / 外 2px 合成 L;
邊帶比兩側都亮(或都暗)> 12 → halo light/dark(px·幀)。內側點須 slot RGB ≈ 合成(未被前件蓋)。
**正對照**:hair_main 外緣 1px 隨機 50% 像素 L+50 → light 125→**483**(負 = b67 125)。召回足夠。

## 教訓
- 再次證實 chunk410:**hair_main 底緣碎屑島同樣是口袋墊料**,清 α 必破洞;碎屑類一律「改色不改 α」。
- 碎屑島底材在 Swish 是另一種色 → 單一靜態色 ΔE 仍 ~42(8-bit Lab);若要再降需幀相依(attachment 切換)或與底材同步的件。
- 暈邊去污的目標色要取「貼邊內側」(dt 2–3),取 7×7 大窗中位數會把邊變得比兩側都暗(dark halo ↑)。

## 結論(chunk413)
- hair_main 碎屑 3 島三條路都被閘擋:改色/去污 → AC1b 系(setup 可見);清 α → 破洞;改歸屬 → AC3p/AC3d/AC14u(口袋塞子被拿走)。
- 碎屑同時扮演「setup 原圖暗斑」+「動畫口袋暗塞子」兩個角色,單件改不了。下一步候選:**改歸屬 + 把島色複製進 hair_under 同位置**
  (tails 帶走 setup 的暗斑;跟頭髮走的 hair_under 繼續塞口袋;需驗 AC14u 外露不升)。

## chunk414 — (i7b) 否定 + 足跡歸因閘 AC-fp → rig_v68 出版
| 輪 | 內容 | HT AC3p core | Swish AC3p core | Swish AC14u sum | 判定 |
|---|---|---|---|---|---|
| b67 | 基線 | 138 | 409 | 4319 | — |
| r0 | = v68(3 島改歸屬 tails) | 148 | 438 | 4734 | 對照(重現 413) |
| r1 | (i7b)+ 島 RGB/α 複製進 hair_under | 148 | 438 | **4759** | ❌ hair_under 綁 bone hair_main 剛體,不跟髮尾 mesh 走 → 塞不到口袋 |
| r2 | 逐島改歸屬 i4 / i5 / i6 | 148/138/138 | 409/438/409 | 4554/4554/4319 | i6(2px)中性;口袋效應由 #4、#5 造成 |
| r3 | 足跡歸因:候選 vs REF 合成 |Δα|≥64 與新可見 hair_under 在 src 移除足跡(+1px)內/外 | — | — | — | 4 動畫 + Arm/Swish 4× 密幀 **足跡外 0** |

- **AC14u 非局部**:close15 閉包取「其他件聯集」,拿掉 6px 碎屑會讓旁邊 REF 早已可見的 hair_under 被重分類成外漏。Swish 超量 415 = 283 重分類 + 132 足跡內新可見,足跡外 0。
- **AC-fp(`tools/mesh_gen/s4_footprint_delta.py`)**:正對照 tails_mass α 侵蝕 3×3 → a_out 37537 ❌;skirt 3×3 洞 → a_out 267 ❌;v68 → a_out 0 ✅。
- **裁決(L3)**:對「懸浮碎屑移除」這類修補,α 幾何閘(AC3p/AC3d/AC14u/AC14d)的回歸若 AC-fp 通過,就判為「移除本身」而放行。目視 `audit_414/cmp_v67_v68_debris.png` 顯示 Swish f10 背景上的暗紅條、Arm f12 粉毛上的黑點都消失。→ **rig_v68 = final**(`rig_v68/gate_adjudication_414.json`)。
- 限制:AC-fp 只證明「改動是局部的」,沒有證明「局部改動比較好看」;後者靠目視 sheet + ΔE。原圖口袋是深藍背景 [5,6,17],遊戲內底圖未知。

## chunk415 — (i8) 剩餘小島:先量「懸浮/可見度」再決定改不改 → rig_v69
- v68 hair_main 剩 2 個小島:#2(5px @273,196,底 choker)、#4(9px @235,379,底 skirt;= 舊 #7)。兩者 **floating 0**(足跡內其他件合成永遠 α≥0.5)→ 不是 413 型懸浮碎屑,α 幾何閘全不變。
- 判準改用 `s4_speck_contrast.py`(島 vs 7×7 外環 Lab ΔE):#2 3.9→3.9(本來就融入,不動);#4 10.5→8.2(Arm 13.3→7.8,髮梢暗段拖過淺色髮面)→ 改歸屬 skirt,全閘 0 回歸 → rig_v69。
- 正對照:足跡像素壓暗 60% → 22.3。注意 speck 是報告指標(未做 null 分布),只拿來比同一島的前後。
