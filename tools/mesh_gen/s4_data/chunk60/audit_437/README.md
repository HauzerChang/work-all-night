# audit_437 — (p6) AC5w ring 參照穩定化(chunk437)
quick work:`Q=/tmp/q8X RIGD=rig_v8X bash rig_v8X/quick_ac5t.sh <layers> v8X`(v84 layers = `bash rig_v84/build.sh /tmp/L84`)→ AC5w 用 `--exp-cache /tmp/q8X/expc`。
- `probe.py`:怪塊像素畫像(ring/全域/色度/sheer/小島)。
- `depth_recall.py`:島區 vs 非島區 × 距主 V 深度分箱的錯位移植召回(pin/hl 各組)。→ `depth_recall_v85*.json`
- `calib_diag.py`:`--pin-diag` 對照(v85 tails 注入 12×12 紫/移植;env DMIN/DMAX/ZONES/NPOS)。→ `calib_diag_v85*.json`
- `results/summary.json`:v83/84/85 × base/pin64/hl3/hl5/diag 與 pad_calib 數字。
