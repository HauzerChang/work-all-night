# rig_v75(chunk 425)— final

= rig_v74 + (i2b) boot_right 貼 Γ 殘亮線修補(綁定/曲線/時窗同 v74):
- 目標:`s4_ridge_ghost`(AC5r)boot_right top tile (288,576) score 0.129(r3 位置自基線版曾旗標 (288,576)/(288,600));
  = v72 `--full` 重紋理後殘下的 boot_left 輪廓 1px 亮邊(Γ 上 t=0,L* 6 vs 周邊 3)。
- 修:`s4_seam_line_fix.py --tiles 288,576,288,600`:H 側 t∈[0,1.5] 沿 Γ 法線抄 t=3 的同件較深 H 像素;99px,全在 front∩α≥250 → setup 0px。
- 指標:AC5r boot top 0.129→0.068(殘線 tile 0.0);AC5g 不變(tails .094 grp2);AC5t_r .095/.077/.064/.045 不變。
- 目視:`audit_425/render_v71_v74_v75_f12_f21.png`(4× 提亮;v71 雙邊明顯、v74 已淡、v75 窄帶上端再平一點 —— **改善很小**)。

全閘:`audit_425/fullgate.sh`(v74 無 REF → v75 含 REF + dense → AC1m 兩版 → gate_table;~55 分)。
gate:375 共同項 **0 回歸**(`gate_table_v74_v75.json`;新項 All/ac5r.AC5r ✅;AC1m json 手動自 work dir 複製進 eval/final/*/ac1m.json);
dense AC3d/AC14d 四動畫 worst_inc 0;setup.png 0px 差。
**all4 新增 AC5r**(`s4_ac5r_gate.sh`,用 AC5g 的 bc 遮罩,~2 秒)。
