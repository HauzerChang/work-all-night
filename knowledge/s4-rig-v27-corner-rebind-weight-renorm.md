# S4 rig_v27(chunk364):三方角點反綁、權重正規化、錨鄰居稽核

## 1. 三方角點:不要只調強度,改「讓所有件在角點共用同一骨場」
- rest_sleeve_r(arm_r)下緣 y=520 同時鄰 rest_tails_r(tails_r)與 rest_torso(chest),角點 (331,520)。
- 袖下緣錨 tails_r 調強(0.35→1)只會把滑移從 sleeve|tails_r 轉到 sleeve|torso(0.8→3.2)。
- 解:把**下層件**(rest_tails_r,region)轉零骨鏈 mesh,接縫邊反綁到第三方的骨(chest),袖下緣也綁 chest → 角點三件同一 chest 場,兩對都 ≤0.15。
  代價:毛上緣 20px 帶跟胸走、不跟 tails_r(Idle 幅度小,AC8 r 0.76–1.25 無折疊)。
- 反例:hair_front_right 下緣 vs rest_torso(頭傾)— 髮整片跟頭,下緣釘 chest 會壓扁(AC8 r_min 0.35)。
  判準:**接縫兩側骨相對位移 ≫ 綁定帶寬**時綁定無解,要改像素(重疊延伸/底墊),不要硬綁。

## 2. builder 權重 round 誤差(`weight_renorm`)
- `s4_rig_build_v2.py` 把權重 round 到 4 位小數但不正規化 → Σw = 1 ± ~1e-4;bind 是相對骨「世界平移」,
  頂點 = Σ w(骨世界 + bind) = 真位置 + (Σw−1)·骨世界 → 骨世界 ~600px 時偏 0.04–0.08px。
- 次像素偏移在高對比切邊(袖羽化下緣)造成 setup 像素差 13 —— 會被誤判成「改綁定弄壞 setup」。
- cfg `weight_renorm: true` → round 後殘差補到最大權重,Σw 精確 1:改權重後 setup 頂點差 = 0(實測 ≤6e-14)。
  預設關(舊版可重現);**v27 起建議都開**,之後「setup 差」閘可用嚴格 0 而非 ≤1。

## 3. 錨鄰居稽核 `tools/mesh_gen/s4_anchor_audit.py`
- 沿每個 anchor2(line/pts)取樣,setup per-slot α 遮罩上 r=3px 內的其他件(**含被上層蓋住的下層件**),
  看其骨集合(slot 骨 + chain/anchor2 骨)是否含錨骨;match_frac <0.2 → STALE,沒鄰居 → ORPHAN;錨骨 = 自身 slot 骨 → SELF(內部釘選,不稽核)。
- 校準:正對照 v25 rest_torso→head(chunk363 實際 stale)✅ STALE;合成 skirt→head、belt→tails_r ✅ STALE;負對照 v27 final 20 錨 0 STALE。
- 初版只看最上層 → sleeve_left 腕部錨 hand_l 誤報(手在袖下);內部釘選點集誤報 → 加 SELF。
