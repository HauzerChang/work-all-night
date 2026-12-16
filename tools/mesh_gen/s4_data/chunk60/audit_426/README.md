# audit_426 — (i2h) AC5r 小件合池(AC5r_small)
- `coverage_v75.txt`(`coverage.py <layers> <bc>`):各件 Γ 旁 H 帶 t∈[0,2] 曝光像素占比;boot_right+tails = 83.7%,其餘 10 小件 16%。
- `calib_pool.json`:p99 / p97 / p95 合池校準(on±4/±8、off4、vcopy、noise×9、orig、edge)。選 p97。
- `ac5r_pool_v71_v75.json`:真渲染 v71–v75(quick_ac5t → s4_ac5g_gate → s4_ridge_ghost --pool-small --pool-pct 97)。
- `ac5r_v75_pool.png`:v75 旗標圖(紅 = 大件 24px、黃 = 小件 12px;本版皆 0)。
重現:`bash tools/mesh_gen/s4_ac5r_gate.sh <layers> <W/T> <out.json>`(已預設 --pool-small --pool-pct 97)。
