# S4:密幀反推修取樣間隱藏楔(chunk402,rig_v58)

## 問題
chunk401 的密取樣閘找到 24 幀看不到的透明楔(Swish 密 f41 239px 等),原因是 chunk398–400 的反推延伸只用了常規取樣姿勢。

## 做法
- `rig_v58/dense_work.sh`:把密渲染(PER_SLOT)和密幀 verts_all.json 包成 all4 格式的 work 目錄,`s4_tail_extend.py --frames` 不用改就能吃密幀。
- 每個楔群拆成一個幀相依底墊件(`s4_split_ext.py`),時窗刻意放在兩個常規取樣時刻**之間** → 常規閘的渲染在修補區逐位元同,改善與回歸只能靠密閘(AC3d/AC14d)判 → 密閘必須掛在 all4(已掛)。
- 非 Swish 動畫也可用 slot_vis(build_v2 依動畫名套用 attachment timeline)。

## 結果
hidden_max:Swish 239→83(剩下的是天然縫和背景口袋)、Idle/HT/Arm 43/78/43→0;278 項 0 回歸。

## 教訓
1. 楔位置在背景旁邊時,先比對 **setup α**,不要只看 L:setup 透明(x<33)又被尾巴圍住的口袋是背景,不封。另外 uint8 LAB ×100 會溢位,L 一定要先轉 float。
2. 密反推的群可以取 hidden 幀 ±1(含鄰近的非 hidden 幀),E 只在時窗內顯示,不會外漏(AC14d 全 0)。
3. 代價:每多一個時窗件就多一個 attachment 切換。若之後要交付 Cocos,要確認 attachment timeline 是 step 切換、不會混色(3.8 attachment 不插值,OK)。
