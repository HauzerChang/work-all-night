# rig_v57(chunk400)— (d2) cluster B 剩餘楔:幀相依顯示底墊件 hair_under3a/b/c

綁定 / 曲線 = rig_v56;layers = rig_v56 + 三個新 part(hair_under 反推延伸的差集),cfg 新鍵 `slot_vis`(`s4_rig_build_v2.py`):setup 隱藏,Tail_Swish 以 attachment timeline 只在需要的幀顯示。

## 問題
v56 的 hair_under 延伸受「同像素在某幀是楔尖、別幀是開放區(外漏)」限制,修剪後 Swish 仍剩 f05 (53,333) 129px、f13 (41,330) 60、f17–f20 (77,341) 35–46。
常駐件無解(r1 全顯示:補到 f05/f18–20,但他幀外漏 400–550px)→ 改**幀相依顯示**。

## 做法
1. `s4_tail_extend.py --frames`(新):依幀分組反推延伸 a=f05、b=f13(seam-close 25)、c=f17–20;`--min-dbg 4`(時窗限制取代外漏顧慮)。
2. `s4_split_ext.py`(新):延伸像素拆成獨立 part(base hair_under 不動)。
3. c 以全顯示渲染 `s4_underlay_trim.py --base-empty --frames 17,18,19,20` 修剪外漏(355→208px)。
4. `slot_vis`:a [0.4067, 0.47)、b [1.0733, 1.1567)、c [1.4067, 1.74)(key 提早 0.01s:t=i/12 取樣浮點落在 key 前,r2 曾漏掉 f05)。

## 輪次
| 輪 | 內容 | Swish AC3p core Σ(24 幀) | f05/f13/f18–20 core_max | 新件外漏(顯示幀) | 結果 |
|---|---|---|---|---|---|
| r0 | v56 | 668 | 129/60/42–46/35 | — | — |
| r1 | 單件全常駐(1215px) | 588 | 3/54/1–3 | 他幀 150–557 ❌;f06/07/09 圍新孔 40–67 | 必須時窗 |
| r2 | 三組件 + slot_vis(key = i/12) | 556 | **129**/58/1–4 | ≤12 | f05 key 0.4167 > 取樣 0.41667 → 未顯示 |
| r3 | key 提早 0.01s | **409** | 3/58/1–4 | ≤12 | 全 all4 + AC1m:234 項 0 回歸(AC3s_c 假回歸 → 修 seam_carry regex) |
| r4 | 96 幀密取樣 | 密 Σ 3027→2299 | 密 f23 2→**174** ❌(a 在 f05–f06 間圍新孔) | a 15 | a 關 key 0.49→0.47 → 密 Σ **2125**,只剩密 f83 1→7(<25);24 幀渲染逐位元同 → 閘表不變 |

## 驗收
- Swish AC3p core Σ 668→409;f05 129→3、f18–f20 42/46/35→1/3/4、f17 楔(77,343)44→(殘餘 20 在 (76,345));AC3p 仍 ❌:f13 58(x≈31,原圖 L=0 背景、setup 透明 = 背景口袋變寬,不封)、f16–17 (117,409) 天然尾間縫(v56 已判)。
- 全閘表 `gate_table_v56_v57.json`:**234 共同項 0 回歸** + 12 項新 AC14u(hair_under3a/b/c × 4 動畫)全 ✅;AC1m/AC1m_r 四動畫 ✅。
- setup.png 逐位元同;他處渲染差每幀 1–3px @ (x≈225,y≈50)(atlas 重新打包後的取樣邊差,Δ>8)。
- `cmp_v56_v57.png`:上 v56、下 v57;欄 = 原圖、96 幀密取樣 d20/d21/d22/d52/d68/d72/d76/d80(洋紅 = 透明)。

## 評估器修正
`s4_rig_seam_carry.py` 底墊名 regex `_under\d*$` → `_under\d*[a-z]?$`:否則 hair_under3a 被當成 hair_under 的「本體件」→ 髮|尾天然分離縫不再判 detach → Swish f10 95px 假回歸。v56 四動畫重算逐位元同。

## 重現
`rig_v56/all4.sh final <rt> /tmp/w56 /tmp/none`(事後 `git checkout -- rig_v56/eval`)→ `cp -r /tmp/w56 /tmp/w56ref`
→ `bash rig_v57/build.sh /tmp/w56/final`(未修剪)→ 以該 layers + 三件 underlay、無 slot_vis 建 Swish 24 幀 PER_SLOT 渲染 + vertex dump 到 <PW>/Tail_Swish
→ `bash rig_v57/build.sh /tmp/w56/final <PW>` → `rig_v57/all4.sh final <rt> /tmp/w57 /tmp/w56ref` → `rig_v56/ac1m.sh`(REF)→ `rig_v57/ac1m.sh ... /tmp/w56/final`
→ `python tools/mesh_gen/s4_gate_table.py rig_v56/eval/final rig_v57/eval/final`。
