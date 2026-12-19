# audit_443 — (a3) HT f05 (194–213,492–530) 小透明塊裁定

結論:**不是缺陷,結案**。是原圖腿|尾頂點間本來就露出的背景縫,跟著件動。rig_v85 不改。

- `a3_verdict.py <quick W> <src>` → `a3_verdict_v85.json`:窗 (184,484,28×28) setup 孔 67px;四動畫逐幀 0–87px(HT f05 72)。
  孔像素原圖色 BGR (10,13,29) ≈ 全域背景 (19,17,28),周邊不透明 (53,46,65);到背景色距離中位 29 vs 68。
  HT f05 孔環帶:tails_mass .98、leg_left .44、sash_train .22。
- `tail_extend_probe.json`:`s4_tail_extend --cover-prefix setup --seam-close 15 --close-excl-self --protect pocket_under --bbox 180,482,215,515`
  缺口 1178px 中 996 反推回「setup 可見的透明處」(= 原圖背景縫被帶著走),可延伸 E 只有 9px。
- E 候選 quick:四動畫窗內孔總數 3399→3387(−12px / 84 幀)、setup diff 0、AC5t_r 不變 → 不值得全閘,不收。
- `ht_f05_sheet.png`:原圖 | HT f00/f03/f05/f08/f12(洋紅 = 透明,5×)。
