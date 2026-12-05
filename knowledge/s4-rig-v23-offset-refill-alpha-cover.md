# S4 rig_v23(chunk 360):平移拷貝要配偏移場、近透明 texel 也要擴色、渲染 α 不是覆蓋率

## 1. AC5h「門檻漂移」其實一半是真退步
- chunk359 判 AC5h Idle/HT ❌ 為自校門檻漂移。逐像素列出 zone 內細線 px:v22 新增的 3 px 全落在 x≈179–181(gap_absorb 對 tails_mass 的 x−14 平移拷貝區)。
- 負對照樣本數 60→300 門檻不變(0.0020/0.0019)→ 門檻本身穩定,不是取樣噪音。
- **教訓**:自校閘 fail 先「列出觸發像素座標」再判漂移;別只看比例/總數。

## 2. 平移拷貝(patch copy)必配低頻偏移場
- 拷貝保紋理(Er)但帶來亮度階(此例邊界平均差 19 階)→ 矩形塊感 + top/black-hat 細線。
- 解法(gradient-domain 簡化版):邊界環上 D = known − 拷貝源;Telea 把 D 內插進洞 → Gauss σ;拷貝 + D。σ 2–8 結果近同,取 5。
- `s4_gap_absorb.py --lower-offset σ`。

## 3. alpha_bleed 的「已知」不能是 α>0
- α=1–8 的近透明 texel 多為近黑 RGB;bleed 視其為已知色 → 黑色經雙線性滲進動態切邊(AC13f)。
- cfg `alpha_bleed_known: 8`:α≤8 也重擴色。改 RGB 只影響 ≤8/255 權重,setup 0 變化;AC13f 四動畫 mean 減半(12–14 → 5–7)。8 與 24 結果相同。

## 4. 渲染幀的 α 通道不是覆蓋率(重要:影響目視)
- spine-webgl 用 `blendFunc(SRC_ALPHA, ONE_MINUS_SRC_ALPHA)` 同時作用於 α:半透明切邊疊在不透明下層 → dst α = a² + (1−a)(最低 0.75)。RGB 正確、α 假性變透明。
- 新增內部切邊(如 v22 把臂獨立成件)後,把幀合成到**亮底**會出現沿切邊的亮輪廓線;chunk359 的「臂左上緣亮髮絲碎點」即此假象。
- `s4_rig_render.js` 新 `ALPHA_COVER=1`:`blendFuncSeparate(s, d, ONE, ONE_MINUS_SRC_ALPHA)`,RGB 位元相同、α 修正(Idle f03 9945 px)。預設關以免動到既有閘校準(α≥128 門檻在 ≤2 層疊邊時不受影響;Idle AC3_holes 洞數小幅變動、判定不變)。
- **目視預覽合成前先用 ALPHA_COVER=1 渲染**,否則內部切邊看起來像縫。
