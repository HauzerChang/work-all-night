# rig_v73(chunk 422)— final

= rig_v72 + (i2c) tails_mass 毛流方向原地修正(綁定/曲線/時窗同 v72):
- 目標:`s4_orient_ghost`(AC5g aerode3)v72 tails_mass 44 旗標 tile ∩ front ∩ exposed = 5362px(`in/mask_tails.png`;`in/bc/` = bake_census v72 quick 四動畫 front/exposed)。
- 修:`s4_hf_reorient.py --L 10 --gmax 6 --erefine 2 --aclip 1.3 --aneg 0.6 --lp-guard 45 --lp-coh 0.3`(LP σ2.5 保留,HF 沿本件 V 期望毛流 LIC + 能量修正 + 振幅上限;LP 自身方向與期望場衝突處不動)→ `s4_hidden_merge`(只收 setup 前件 α≥250 下像素)。2455px 改、α 不動、setup 0px 差。
- 指標:AC5g tails 44→27(rate 0.26→0.168,仍 ❌ 報告項)、AC5o tails low 14→17(✅ rate 0.072 grp 3/5)、AC5t_r .093/.077/.063/.044(v72 .093/.077/.064/.045)、dL<−12 4px。
- 目視:`audit_422/crops_v73.png`(目標區 3× 前後)、`audit_422/render_v72_v73.png`(動畫幀)無黑斑 / 方塊。

重建:`bash rig_v73/build.sh`。全閘:`rig_v73/all4.sh final <rt> /tmp/w73 /tmp/w72`(REF = v72 all4 無 REF 版)+ `ac1m.sh cfg_final.json /tmp/w73/final <rt> /tmp/w72/final`。
gate:374 共同項 **0 回歸**、0 改善(`gate_table_v72_v73.json`);dense AC3d/AC14d 四動畫 ✅;AC1m 四動畫 ✅。
