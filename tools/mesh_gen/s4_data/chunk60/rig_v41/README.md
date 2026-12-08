# rig_v41(chunk379)— 上層隱藏補料蓋住下層可見內容(wrong-top)清除 + 新閘 AC1b

綁定 / cfg 參數 = rig_v40;只換 layers(`build.sh` 逐位元重現 = r5)。

## 發現:setup 有 4 塊整塊錯色,AC1(全域平均色差 ≤6)抓不到
新 `s4_setup_blob.py`(AC1b):角色內 d=max_c|src−render|,median3 後 >40 的連通塊(≥40px)。v40:
| 塊 | 面積 | 平均 d | 最上層 | 成因 |
|---|---|---|---|---|
| (276,184) 領結 | 974 | 98 | head | head 的頸部隱藏補料(畫在最上)把紅色領結整個蓋掉 |
| (152,447)+(155,484) 手腕 | 366+184 | 83/65 | sleeve_left | 袖的隱藏補料蓋住紅手環 |
| (228,549) 靴口 | 177 | 88 | leg_left | 腿畫在靴之上,腿的補料在靴口成膚色「透鏡」(STATE (b) 項的本體) |
| (218,396) | 48 | 52 | sleeve_left | 下面沒有件(原圖暗溝)→ `no_under`,不修 |

分類:塊內 ≥30% 像素「其下有 α≥250 件比最上層更像原圖(差 >15)」→ `wrong_top`(可修);AC1b = wrong_top 塊數 ≤0。
校準:正 = v40 4 塊 wrong_top 全抓 + 合成貼他處像素 18×10 塊 30/30;負 = v41 0。

## STATE (b) 項結論:0<α<128 綠底細線 = 渲染 α 假象
`ALPHA_COVER=1` 真覆蓋率渲染:透鏡外圈 α 182–207 → 255,RGB 逐位元相同;角色內 α<250 像素 1350 → 148(真半透明只剩 148,其中 α<128 96)。
綠底細線是 blendFunc 對 α 也用 SRC_ALPHA 的 a²+(1−a) 假透明(chunk360 已記),**不是破圖**;靴口真正的問題是透鏡內部錯色(AC1b)。

## 方法(`s4_wrong_top_fix.py`,多層)
逐像素:Q = 與原圖最近(tie 8)的最上層 α≥250 件;若最上層比 Q 差 ≥margin 15 → Q 之上所有比 Q 差 ≥15(或半透明)的件在 layer 清 α=0(露出 Q)。
只改 manifest 件(rest_* 不動)。兩段:thr40/min40 → 重渲染 → thr30/min20。

## 輪次
| 輪 | 內容 | AC1b 塊(thr40) | 閘全表(vs v40, 192 項) | 結果 |
|---|---|---|---|---|
| v40 | 基線 | 5(wrong_top 4) | — | — |
| r1 | 單層清(只清最上層) | 2 | ❌ AC11c/AC11r ×4(leg_right\|boot_left 新切縫 slip 6.8)、AC12n HT(choker 10) | 棄:清 head 後露出 hair_front_right 暗補料;清 leg_left 後露出 leg_right 邊 |
| r2 | 多層清、skip 腿 | 2 | 0 回歸 | 領結/手環 ✅,靴口未修 |
| r3 | 多層清(含腿) | 1(no_under) | 0 回歸 | 靴口透鏡消失 |
| r5 | r3 + thr30/min20 第二段 | 1;thr30 wrong_top 4→0 | 0 回歸 | **final**(臉緣 3 處髮絲恢復) |

## final vs v40
| 動畫 | AC1 color_diff | 透明縫 Σ(close9) | AC3p core | holes max | AC5t |
|---|---|---|---|---|---|
| Idle | 0.63→**0.12** | 14362→14372 | 45→47 ✅ | 167→168 | 0.092 |
| Head_Tilt | 0.63→0.12 | 27713→27743 | ✅ | 168→169 | 0.089 |
| Arm_Sway | 0.63→0.12 | 26962→26986 | 107→110 ✅ | 146 | 0.078 |
| Tail_Swish | 0.63→0.12 | 31271→31303 | 1344→1351 ❌(cluster B,同前) | 141 | 0.087 |
布林閘全表(`s4_gate_table.py`,50 項/動畫):**0 回歸**,新 AC1b/AC1b30 ✅;長期 ❌ 不變。

## 目視
`cmp_v40_v41.png`(src | v40 | v41 綠底):領結(setup + HT f09)、手環(Arm f12 動作幀)、左頰髮絲、靴口全部回到原圖樣貌。

## 重現
`rig_v40/all4.sh final <rt> /tmp/w40 /tmp/none` → cp 成自身 REF 重跑 → `bash rig_v41/build.sh /tmp/w40/final/Idle/fr <rt>` → `rig_v41/all4.sh final <rt> /tmp/w41 /tmp/w40`(`NODE_PATH=$(npm root -g)`)→ `python tools/mesh_gen/s4_gate_table.py rig_v40/eval/final rig_v41/eval/final`。
