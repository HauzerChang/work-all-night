# rig_v56(chunk399)— (d) Swish f17–f23 髮|尾楔尖 cluster B:hair_under 反推延伸 + 外漏反推修剪

綁定 / 曲線 = rig_v55;layers = rig_v55 + `hair_under` 畫布 pad(R80/B110,manifest offset/size 同步)+ 延伸 571px。

## 問題
Tail_Swish 後半(f16–f23)尾巴下擺,hair_main 下緣與 tails_mass 上緣間張開楔形透明(AC3p 非口袋 core:f17 280、f18–f23 83–141;cx≈84,cy≈340,dbg 21–25)。
setup 時該處是 tails_mass 實心(被尾巴蓋的髮下方)→ 原底墊 hair_under(綁 hair_main、在 tails_mass 下)只覆蓋 x18–66。

## 做法
1. `s4_tail_extend.py --slot hair_under`(chunk399 新選項):`--pad`(擴畫布)、`--seam-close 15`(缺口只收渲染 close15 內 = 楔/縫,不收尾巴擺走後的開放大片)、
   `--min-dbg 14`(距 setup 透明 ≥14 = AC3p 非口袋深楔)、`--close-excl-self`、`--anims Tail_Swish`、`--k 4`(region 4 角仿射)。E 1011px(bbox 62,300,150,365)。
2. `s4_underlay_trim.py`(新):E 版渲染各幀 AC14u 新外漏(不在 v55 同幀外漏)反推回圖層刪除,只刪延伸像素 → cut 440,留 571。

## 輪次
| 輪 | 內容 | Swish AC3p core Σ(f17/f19/f23) | HT AC3p | AC14u hair_under Swish(max/Σ;excess max) | 結果 |
|---|---|---|---|---|---|
| r0 | v55 | 1320(280/141/83) | ✅ 137 | 279/4374 | — |
| r1 | E bbox x≥30(1182px) | 447(172/0/3) | ❌ 208(楔口被圍成新封閉孔 (37–48,326–341)) | 723/8595 ❌ | 楔口凸出平色塊 |
| r2 | bbox x≥62(1011px) | **372**(172/0/3) | ✅ 138 | 569/6498 ❌ excess 309 | 同像素 f19 是楔尖、f00/f23 已是開放區 |
| r3 | bbox x≥78(732px) | 504(f05 回 134) | ✅ | 362 ❌ excess 102 | 負結果 |
| r4 | r2 + 外漏反推修剪(留 571px) | **668**(216/46/3) | ✅ 138 | 280/4372 ✅ excess ≤2 | **final**,234 項 0 回歸 |
(未用 r0 前排除的 r0' 寬版:不加 seam-close 時 E 6040px = 把尾巴擺走後原圖粉尾位置整片填成髮色 = 發明內容 → 棄。)

## 驗收
- Swish AC3p core Σ 1320→668(f18–f23 137/141/131/118/108/83 → 42/46/37/2/2/3);Swish AC3p 仍 ❌(f05 134、f16–17 = 尾間天然縫移入,見下)。
- 剩 (117,409) f16–f17:反推回 tails_mass 2100/2159 落在 setup 可見處 = 尾與尾之間的天然背景縫隨擺動移入,運動固有,不補(L3)。
- f05 (53,333) 楔:x≥62 的延伸可補(r2 f05 5),但同像素在 f00/f20–24 外漏 → 修剪後回 134;取「不外漏」優先。
- setup:f00 Idle/HT/Arm 22/34/25 px 變,最大 Δ14/255,皆在 tails_mass 半透明邊(α 223–249)下或 hair_under 重新取樣的原邊緣 → 非可見內容變更。
- 全表 `gate_table_v55_v56.json`:234 項 0 回歸。`cmp_v55_v56.png`:上 v55、下 v56;欄 = 原圖、Swish f05/f17/f18/f19/f21/f23(洋紅 = 透明)。

## 重現
`rig_v55/all4.sh final <rt> /tmp/w55 /tmp/none`(事後 `git checkout -- rig_v55/eval`)→ `bash rig_v55/ac1m.sh rig_v55/cfg_final.json /tmp/w55/final <rt>`
→ `bash rig_v56/build.sh /tmp/w55/final`(step1 → /tmp/L56b)→ 以 /tmp/L56b 為 layers 跑 all4 得 /tmp/w56b(或暫把 cfg layers 指向 /tmp/L56b)
→ `bash rig_v56/build.sh /tmp/w55/final /tmp/w56b/final` → `rig_v56/all4.sh final <rt> /tmp/w56 /tmp/w55` → `bash rig_v56/ac1m.sh rig_v56/cfg_final.json /tmp/w56/final <rt> /tmp/w55/final`(cp fr/ac1m.json 進 eval)
→ `python tools/mesh_gen/s4_gate_table.py rig_v55/eval/final rig_v56/eval/final`。
