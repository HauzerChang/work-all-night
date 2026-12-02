images: ref/leg_right.png,ref/leg_right_r3_mask.png,ref/leg_right_r3_preview.png,ref/composite.png

# 任務 08:補圖 leg_right(第三輪:窄遮罩)

> 2D 遊戲角色插畫的 Spine 拆件補圖工作(九尾狐角色的右腿),純插畫色塊,無敏感內容。

**briefs/00_style.md 不適用本任務,請忽略。**

## 輸入
- `ref/leg_right.png`:要補的部件(RGBA,460x898,透明背景),從 `ref/composite.png` 切出。
- `ref/leg_right_r3_mask.png`:需補區遮罩(白=重繪,黑=原樣保留),938 px,約 x239–329 / y545–589。這輪遮罩刻意縮小、貼著部件輪廓。
- `ref/leg_right_r3_preview.png`:整張圖上紅色標出需補區。

## 要做什麼
右腿(淡粉膚色)伸進靴筒的部分。白色區是腿在靴口邊緣被靴子蓋住的一圈窄帶:把腿的膚色與陰影自然延伸過去,像是靴子拿掉後腿還在那裡。
- 只延續 `leg_right` 本身,不要畫進遮擋它的件。白色區是「被遮住的部件延伸」,不是新的獨立物件:**不要畫成浮在旁邊的條帶或色塊**。
- 顏色、光影、筆觸與既有像素無縫銜接;白色區之外原本透明就保持透明。

## 硬性要求
1. 輸出 RGBA PNG,460x898,座標與輸入完全相同(不裁切、不縮放、不位移)。
2. 遮罩黑區像素(含 alpha)與 `ref/leg_right.png` 逐像素相同。
3. 邊緣 alpha 柔和過渡;不加背景、文字。

Save the result as `out/leg_right_r3_filled.png`
