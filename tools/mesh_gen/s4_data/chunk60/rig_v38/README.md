# rig_v38(chunk376)— tails_mass 曝光隱藏區重補(修正版曝光)+ hair_main 交界 α 裂縫補實

綁定 / cfg 參數 = rig_v37(= v36);只換 layers(`layers_final` = rig_v35 + 下列兩步,`build.sh` 可逐位元重現)。

## 起因
chunk375 修了曝光圖(底墊不再算遮擋 → +21% 曝光),以新曝光重跑 AC5t:v37 **Idle 0.151 / HT 0.160 / Arm 0.140 ❌**(門檻 0.137),Swish 0.121。
flag tile 目視:(336,80)(448/464,96) 髮/手輪廓暗線殘在隱藏補圖、(208–240, 400–790) 身體/裙/靴像素殘留(多是 1–2px 窄帶)。
另在 Swish f11–f13 渲染看到尾尖擺出時的**黑斷線** → 查因 = tails_mass 在 hair_main 交界的 **1px α≈0 斜線(α 裂縫)**:setup 時透出底墊/背景(v37 setup 本身就有黑斷線),擺動時跟尾巴走。曝光圖只追 α≥128 像素 → 裂縫是盲區。

## 步驟(build.sh)
1. 四動畫曝光聯集(39258 px)→ `s4_texture_gate.py` 聯集 gate(24/177 flag)→ `s4_patch_fill.py`(rig_v6 參數:patch 13、grow 6、smooth 11、EM 4、foreign 1.0、residue 3、alpha_close 7)。
2. `s4_hidden_merge.py --opaque 250 --setup-slots`:只接受 setup 時上層件**渲染合成** α≥250 蓋住的像素(r1 用 manifest hidden → setup 變 175px:hair_main mesh 沒畫到的 layer α 像素)。併入 12420 px。
3. `s4_alpha_crack_close.py --near hair_main`:close7(α)−α>30 且距 hair_main ≤2px 的裂縫 179 px → α=255、TELEA 色。

## 輪次
| 輪 | 內容 | AC5t I/HT/Arm/Sw(門檻 0.137) | AC5cv 可見細暗線 Σexcess | setup>8 px | 其他閘 | 結果 |
|---|---|---|---|---|---|---|
| v37 | 基線(修正曝光) | 0.151/0.160/0.140/0.121 ❌❌❌✅ | 33/58/75/274 | — | — | — |
| r1 | 曝光聯集 patch_fill,併 manifest hidden | 0.096/0.10/0.088/0.076 ✅ | 14/17/17/115 | **175** | 同 v37 | 棄:setup 變 |
| r2 | 同 r1,併入改用渲染合成 α≥250 | 0.11/0.11/0.096/0.083 ✅ | 14/17/17/115 | **0** | 同 v37 | 可行,但黑斷線仍在 |
| r3 | r2 + 所有近 hidden 的 α 裂縫補實(1451px) | 0.135/0.139❌/0.122/0.114 | 同 r2 | 1318 | AC11c/AC11r ❌(boot_right\|tails 切線 slip 0→4.9)、Swish AC3s_c ❌、AC9c 新孔 | 棄:太廣 |
| **r4** | r2 + 只補 hair_main 交界裂縫(179px) | 0.096/0.11/0.088/0.083 ✅ | 14/17/17/115 | 173(往原圖靠:L1 54.5→17.8) | AC9r setup 686→546;Swish AC3p core 329→1275(見下) | **final** |

## 誠實註記:Swish AC3p 數字變差 = 評估器盲區被揭開,不是新縫
- r4 新增的 817 個 AC3s 元件像素中,只有 11 個附近有渲染變化(>8);其餘幀像素與 v37 完全相同。
- 機制:AC3s 會扣「setup 天然縫隨件攜帶」;v37 的 α 裂縫本身就是 setup 天然縫,把相連的髮|尾背景口袋(Swish f17–f23 尾尖上方黑楔,x74–100,y339–349)一起扣掉。裂縫補實後口袋不再相連 → 被計入。**口袋在 v37 就看得見**(目視 `crack_fix_v37_vs_v38.png` 與 f18 crop 相同)。
- setup 改變 173 px 全在裂縫處,改後更接近原圖(該處 v37 透出底墊暗色)。AC1 ✅。

## 新工具/參數
- `s4_render_foreign.py`(AC5f/AC5cv,只報告):每幀「真的看得見的 tails_mass 像素」異色(對 f00 可見區 palette)與細暗線計數,excess 對 f00。AC5f Swish f13 ~890 主要是尾尖粉色高光(f00 被髮蓋,天然),未作閘。
- `s4_exposed_hidden.py --alpha-crack K`:另輸出 crack / crack_exposed / crack_seen_unhidden。
- `s4_hidden_merge.py`、`s4_alpha_crack_close.py`(見上)。
- run.sh 末加 AC5t(calib)+ AC5f/AC5cv。

## 重現
`rig_v37/all4.sh final <rt> /tmp/w37 /tmp/w37`(自身 REF)→ `bash rig_v38/build.sh /tmp/w37` → `rig_v38/all4.sh final <rt> /tmp/w38 /tmp/w37`(`NODE_PATH=$(npm root -g)`)。cfg_r1–r4 的 layers 指 /tmp/<scratch>,需依上表重產。
