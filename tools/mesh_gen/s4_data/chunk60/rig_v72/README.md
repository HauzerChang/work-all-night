# rig_v72(chunk 421)— final

= rig_v71 + (i2) boot_right 內「boot_left 右緣亮邊幽靈」重紋理(綁定/曲線/時窗同 v71):
- 偵測:`s4_orient_ghost.py`(AC5g 方向場異常,aerode 0 版)v71 boot_right 11 個旗標 tile ∩ 曝光 ∩ baked = 1020px(`in/mask_boot_right.png`)。
- 修:`s4_hf_inject.py --full --ew 40 --grow 2`(整塊搬本件 V 同色塊含低頻 + 均色平移)→ `s4_hidden_merge`(只收 setup 前件 α≥250 下像素)。1606px 改、α 不動、setup 不變。
- 目視(Arm_Sway f21,`audit_421/boot_fix_f21.png`):雙邊亮線大致消失,底端殘一點淡塊。

重建:`bash rig_v72/build.sh`。全閘:`rig_v72/all4.sh final <rt> /tmp/w72 /tmp/w71`(REF = v71 all4)+ ac1m 兩版。
gate:374 共同項 **0 回歸**;improve Swish AC3g 僅因 REF 由 v70 換成 v71(417 已裁決項),非本修補效果(`gate_table_v71_v72.json`)。
census:boot_right baked 3348→3321、foreign 5→5、ghost 1→2px(可忽略);AC5t_r(tails)不動 .093/.077/.064/.045;AC5p ✅。
