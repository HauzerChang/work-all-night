# S4 chunk372:AC3p 口袋變寬分類 + cluster B(Swish 楔尖)背襯/降幅負結果

## 結論
1. **AC3p**(`tools/mesh_gen/s4_seam_pocket.py`):AC3s 元件中「連到 setup 透明區且 setup 距透明中位 ≤14px、≤100px」= 背景口袋變寬,不計。
   合成正對照 128 例旗標 84%、像素 97.7%;盲區 = 開進既有口袋的縫(與口袋變寬幾何上不可分,只能靠大小上限 100 擋大的)。
   v33:Idle/HT/Arm 首次在「縫」類閘上全過(AC3p);Swish 剩 cluster B + f13 封閉型 A。
2. **cluster B** = 尾巴扇面張開時楔形透明區的尖端伸到袖下(setup 時是尾巴實心處,dbg 30–42,所以不是 pocket)。
   - 靜止背襯(tails_back 綁 hip/arm_l,幾何定義:袖外帶 × setup 深處)讓 Swish seam 885→1327–2698:背襯把**開口的楔封成內部洞**,且外漏(AC14u 57–6823)。
   - 降 Swish 尾鏈幅度 0.9/0.8/0.6:縫換幀出現,非單調;0.6 AC9c 退。
   - ⇒ B 是運動設計(扇面張開)的固有幾何;要消除需改「尾巴扇面材質」(逐條尾巴 = bridge 第三輪單條狐尾)或接受。
3. AC14u 已對所有 underlay 跑(run.sh);hair_under2 漏 0,hair_under 為 v33 基線。

## 教訓
- 背襯/底墊在「開口向外的楔」只會把開口封住變洞 —— 先看縫元件所屬透明區是否通外部(conn)再決定補法。
- 合成正對照用小平移(3px)在本 rig 0 出縫(件間重疊足),要 6–14px 才有樣本;報告需扣該幀基線縫(Swish f10 已有 70px)。
