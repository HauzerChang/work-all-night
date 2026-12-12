# S4 chunk399:cluster B(Swish 髮|尾楔尖)— 底墊反推延伸 + 外漏反推修剪(rig_v56)

## 結論
1. cluster B 上半(hair_main 下緣 | tails_mass 上緣,f17–f23)**可補**:用綁 hair_main、在 tails_mass 下的 `hair_under` 反推延伸,
   AC3p core Σ 1320→668,f21–f23 清零、f18–f20 137→~42。chunk372「背襯封口/外漏」的負結果是**靜止背襯 + 全區**;
   改為(a)綁會跟著動的那一側(hair_main)、(b)種子只收 close15 內深楔(`--seam-close 15 --min-dbg 14`)、(c)外漏反推修剪 後可行。
2. 下半 (117,409) f16–f17 **不補**:反推回 tails_mass 有 97% 落在 setup 可見(圖層透明)處 = 尾間天然背景縫隨擺動移入,運動固有。
3. **跨幀角色互換**是延伸類修補的核心限制(同 chunk398「同一延伸像素不同幀不同角色」):同一 hair 相對位置在 f19 是封閉楔尖、在 f00/f23 已是開放背景。
   取捨:外漏(露在輪廓外的平色塊,目視明顯)> 楔尖(透明,深色背景下不明顯)→ 以 AC14u 為硬約束,修剪後楔部分重開(f05、f17–f20)。

## 方法(可重用)
- `s4_tail_extend.py` 新選項:`--pad L,T,R,B`(region 底墊擴畫布,manifest 同步)、`--seam-close K`、`--close-excl-self`、`--min-dbg D`。
  region attachment 用 `--k 4`(4 角仿射)。
- `s4_underlay_trim.py`:候選渲染的 AC14u 新外漏(對 REF 同幀)反推回圖層,只刪延伸像素(以 --base 原圖層判定)。一次修剪即 excess 309→≤2。

## 負結果
- 不加 seam-close:E 6040px,把尾巴擺走後原圖粉尾的位置整片補成髮色 = 發明內容。
- bbox 起點 30:楔口凸出平色塊,並把楔口圍成新封閉孔(HT AC3p 退)。
- 單純縮 bbox(x≥78):f05 楔回來且 AC14u 仍 excess 102 → 縮範圍不如反推修剪精準。
