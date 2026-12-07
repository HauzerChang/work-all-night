# S4 chunk373:rest_* 下件的異件碎塊歸位(rig_v35)

## 結論
1. rest_*(rest_torso/rest_head/rest_sleeve_r/rest_tails_r)不是 manifest 件,而是 builder 從**一張全幅 rest_fg** 依位置切出。
   碎塊要歸到 rest_* → 直接改 rest_fg 同像素(O over rest)即可,builder 的 split 規則會把它分到正確的 rest 件。setup 合成不變(差 2px,皆 ≤8 的 AA)。
2. 迭代式搬移要在 O 失去像素後**同時重算 O 的足跡**;只更新 S 會讓疊在同像素的上層碎塊下一輪仍判 S=O(已搬空)→ 殘 1px。
3. 四動畫 AC12g / AC12g_r 都 0;其他閘與 v34 完全相同。可見度低(4× 才勉強看出),屬「量化殘留歸零」型改善。

## 教訓
- 改 atlas 內容會讓 atlas 重排 → 遠處 1–5px 取樣差;判斷改動是否定位要以「離改動點距離」分層,不要用全圖像素差。
- margin 0.8 下除 tag_pendant 外的小島對 margin 敏感(0.3 只剩 tag_pendant);沿用 chunk369 校準值,不為本批重調。
