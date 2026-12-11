# S4 chunk397:動態口袋靜止底墊(pocket_under)與「新件」閘語意

## 結論
1. **夾在相對運動件之間的件內口袋,用靜止底墊補**(綁 hip、最底層):不跟任何件走,所以不會像 chunk378 r4/r5 單件補那樣被帶走/重開。
   底墊遮罩 = setup 透明且原圖有內容的種子 R + 四動畫任一幀透明、距 R ≤30 的擴張帶;擴張帶色只由 R 外推(TELEA),不碰周邊件色 → 無蓋件拷貝。
   效果:袖|裙|腿口袋每幀透明 400–450px → ≤7px,setup 補上像素與原圖完全一致。
2. **加一個新件會讓三類閘「語意性」誤報**,不是畫面回歸:
   - AC14u(底墊外漏,close15):口袋本身 >15px 寬 → 用 fill-holes「封閉內洞不算外漏」(出剪影的外漏仍抓)。
   - AC12v(蓋件夾縫帶):底墊不是切出件,排除所有 `*_under`。
   - AC1m_r(對 REF 新旗標):上層 H 原本蓋在透明上,底下多了 V 就變成「H 蓋 V」新旗標 → 排除下層 = 新件、或 top = 新件且 REF 原本是洞、或顯示與 REF 差 ≤3。
   原則:**回歸閘比的是畫面;只有「畫面有變」且「蓋住原可見內容」才算回歸**。新件存在時才啟用,舊版本對比逐位元同。
3. **雷:uint8 Lab × 100 溢位**(numpy 2 不升型)→ 口袋原圖 L 中位算成 0.6,差點誤判背景。L 換算一律先 `astype(float32)`。

## 指令
- `python tools/mesh_gen/s4_pocket_underlay.py <layers> <out> --src <src> --setup <Idle/fr/f00.png> --frames <4 anim fr dirs> --bbox x0,y0,x1,y1 [--dist 30 --lmin 13 --dil 2]`
- cfg:`underlay += {"name":"pocket_under","bone":"hip","below":"tails_mass"}`;`s4_underlay_leak.py ... --interior-ok`
