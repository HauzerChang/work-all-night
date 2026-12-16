# rig_v74(chunk 423)— final

= rig_v73 + (i2e) tails_mass LP 尺度毛流方向修正(綁定/曲線/時窗同 v73):
- 目標:`s4_orient_ghost`(AC5g aerode3)v73 tails_mass 27 旗標 tile ∩ front ∩ exposed = 3264px(`in/mask_tails.png`;`in/bc/` = bake_census v73 quick 四動畫)。
- 修:`s4_hf_reorient.py --L 10 --gmax 6 --erefine 2 --aclip 1.3 --aneg 0.6 --lp-L 16 --coh-guard 0.417 --cg-pad 0 --cg-iters 5`
  (LP 也沿期望毛流 LIC;不用 lp-guard;修後 AC5o 相干新掉到門檻下的 tile 撤回)→ `s4_hidden_merge`。2746px 改、α 不動、setup 0px。
- 指標(quick):AC5g tails 27→**15**(rate .168→.094,grp 5→2)**首次 ✅**;AC5o tails 17→18(rate .076 grp 4 ✅);AC5t_r .095/.077/.064/.045(v73 .093/.077/.063/.044);新暗/亮像素 2/1。
- 目視:`audit_423/crops_v74.png`、`audit_423/render_v73_v74.png` 無黑斑 / 方塊。

全閘:`rig_v74/all4.sh final <rt> /tmp/w74 /tmp/w73`(REF = v73 all4 無 REF 版)+ `ac1m.sh cfg_final.json /tmp/w74/final <rt> /tmp/w73/final`(寫法 `audit_423/fullgate.sh`)。
gate:366 共同項 **0 回歸**(`gate_table_v73_v74.json`;AC1m 8 項 json 在 work dir,已手動複製進 eval/final/*/ac1m.json,四動畫 ✅);dense AC3d/AC14d 四動畫 ✅;setup.png 0px 差。
