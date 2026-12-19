# audit_442 — (p7) AC5w 島區召回低的原因(chunk442)
環境:`Q=/tmp/q85 RIGD=rig_v85 bash rig_v85/quick_ac5t.sh rig_v85/layers_final v85`;AC5w 快取 `--exp-cache /tmp/q85/expc`(首跑 ~80 秒自建,base 輸出 = `rig_v85/eval/final/All/ac5w.json` bit-exact)。
- `miss_anatomy.py <layers> <work> <expc> <out> [n] [seed] [main|ring]`:tails 島區/非島區 × 深度 20–40/40–70 錯位移植,每例記 hit、閘真 tile ring 半徑、移植色到 ring 內島 V / 主 V 最近色距。
  `main` = 437 原控制組(「近」= 60px 內主 V);`ring` = 近 = 閘真 ring 內全 V(另報候選通過率 cand_pass)。→ `ma_main_s7/s11.json`、`ma_ring_s7/s11.json`
- `gamut_map.py <layers> <work> <expc> <out.json> <out.png>`:每曝光 H tile 的 ring 色域覆蓋率 cov 與 off-gamut(別件色 ≥30)比例,按島/中/非島 × 深度分箱。→ `gamut_tails_v85.json/.png`(紅 = cov ≥.95,黃 ≥.8,綠 <.8;洋紅 = V 針孔小島)
- `gamut_diag_v85_summary.json`:`s4_weird_fill --gamut-diag 0.95` 各件摘要。
