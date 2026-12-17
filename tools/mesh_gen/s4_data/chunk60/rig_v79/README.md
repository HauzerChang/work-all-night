# rig_v79(chunk 431)— **final**(取代 rig_v78)

= rig_v78 流程,唯一差異:tails_mass 平塊 HF 注入加 (i7) 限幅 `--e-cap 1.3 --hf-clip 95`
(gain 1.6 搬來的來源塊含單點暗白高反差筆觸 → AC5t_r crack;限幅後注入對 AC5t_r 的代價歸零)。
重現:`bash rig_v79/build.sh [out] [work]`(包 `audit_431/build_var.sh`;~1 分,逐位元同 layers_final)。綁定/曲線同 v78(cfg 只改 layers + _note431)。

## 驗證
- quick:AC5t_r .104/.085/.067/.048(v78 .104/.096/.079/.056;注入前 L1 同值)、AC5p_knn tails 439(=)、AC5w weird_exp 182(v78 189)、AC5o/AC5L 不變。
- **全閘(REF v78,`audit_431/fullgate.sh`)**:379 項 **0 回歸**(`gate_table_v78_v79.json`),AC1m 4/4 ✅(setup_max 0);全閘 AC5t_r .104/.085/.067/.048。
