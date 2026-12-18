# audit_439 — (i2i) AC5g delta 型 self 檢查 + HF 方向直方圖(多峰)距離

- `calib.sh` → `calib.txt`:r1 小注入(n=1–3 × 5 seeds)tier-1 vs `s4_self_delta`(k1/k2 × dmargin 0/5/10):負對照 0 紅、tier-1 綠正對照救回 1/15。
- `diag.py`:r2 tier-1 綠案注入塊 tile 狀態(lowcoh 化、部分覆蓋稀釋、REF 已旗標)。
- `ohist_probe.py`(→ `tools/mesh_gen/s4_orient_hist.py`)、`blockrec3.py`、`calib3.sh`、`summ3.py`:r3/r4 塊召回 n=8;`calib3_<ref><dex>_<nb>.txt` 參數掃(`calib3_all18.txt` = all/18/12)。
- `calib5.sh` → `calib5.txt`:r5 rig 級小注入 self∪oh delta:負 0/45、救回 2/17。
- `hist_oh.txt`:歷史版 oh 旗標 v71 26 → v85 21。
- `og_v85_self18.json`、`oh_v85.json`:v85 REF 基線(之後 delta 用)。
