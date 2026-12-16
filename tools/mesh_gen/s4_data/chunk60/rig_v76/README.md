# rig_v76(chunk 427)— ✅ final(取代 rig_v75)

= rig_v75 + (i2d) **leg_left AC5h 形狀幽靈修補**(綁定 / 曲線 / 時窗同 v75):
- AC5h(`s4_shape_ghost.py`,v75 quick 遮罩 `in/bc/leg_left.npz`):leg_left 曝光 H 剪影貼內部 Γ 且平行 test .78 > thr .68。
- 修:`s4_shape_ghost_fix.py --parts leg_left --k 8 --near 8`:E∩par 8px 內、front ∩ dilate(α,8) 新增 α=255、RGB = TELEA 本件色;192px。
  只動 front(α≥250 前件下)→ `s4_setup_composite_diff.py` setup 合成 **0px**。重現:`bash rig_v76/build.sh`(已驗證逐位元同)。
- 效果:92 幀中 88 幀 leg_left 與暗色 sash 之間 1px 透底亮縫被蓋掉(`audit_427/leg_left_fix_TS_f07_v75_v76_diff.png`);
  Tail_Swish AC9r tails 孔 max 108→102(❌→✅,f01 108→98)。
- 全閘(`audit_427/fullgate.sh`,REF=v75 + dense + AC1m):**376 共同項 0 回歸**、1 改善(Tail_Swish/holes.AC9r);
  新項 AC5h_pool ✅(.568/.628)、AC5h 逐件 ❌(hfl/hfr/skirt,只報告)、AC5r_small ✅(leg_left 進池 1 tile ≤1)。
- all4.sh 新增 AC5h 一行(`s4_ac5h_gate.sh`)。quick 健檢:`Q=/tmp/q76 RIGD=$D/rig_v76 bash $D/rig_v76/quick_ac5t.sh $D/rig_v76/layers_final v76`
  → .098/.080/.065/.046。
