images: ref/tails_mass.png,ref/tail_single_A_preview.png,ref/composite.png

# 任務 11:生成單條狐尾 A(去背)

> 2D 遊戲角色插畫的 Spine 拆件補圖工作(九尾狐角色的單條尾巴),純插畫色塊,無敏感內容。

**briefs/00_style.md 不適用本任務,請忽略。**

## 輸入
- `ref/tails_mass.png`:九條狐尾黏在一起的整塊部件(RGBA,460x898)。
- `ref/tail_single_A_preview.png`:紅框標出要獨立出來的那一條:最上方那條、從身體往左上甩出、尖端粉紅的狐尾。紅框約 x10–235 / y280–405。
- `ref/composite.png`:整張角色圖,參考畫風。

## 要做什麼
畫出**這一條狐尾的完整樣子**,單獨一條、去背:
- 位置、角度、大小、毛色與紅框內那條尾巴**完全對齊**(疊回原圖要重合),畫風、白毛+粉紅尖端漸層、毛流筆觸一致。
- 原圖中被其他尾巴、身體、披帛擋住的部分要補完整(尾巴根部延伸到約 x215,y520 的腰後方)。
- 只有這一條尾巴,其他尾巴、身體、背景都不要畫。

## 硬性要求
1. 輸出 RGBA PNG,460x898,座標與輸入相同;尾巴以外全透明。
2. 邊緣毛髮 alpha 柔和,不要硬邊或白邊。

Save the result as `out/tail_single_A_filled.png`
