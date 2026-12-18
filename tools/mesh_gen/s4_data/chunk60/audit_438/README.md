# audit_438 — (i2g) AC5g 塊召回:非 V 方向參照(self-ref)

- `selfref_probe.py`:候選參照的預測力(V tile null)。shape prior(α 距離場方向)tails p95 86.6° → 無用;self(本件 V∪H α tile 場,排除 d<dex)p95 33°(≈ tier-1 35°)。
- `calib.sh` + `blockrec2.py`:v85 layers + v85 曝光 masks 注入(audit_424/inject.py),tier-1 / self / 聯集塊召回。`calib_tails.txt`、`calib_boot.txt`、`calib_summary.txt`。
- `hist_self18.jsonl`:歷史版(v85 masks)self 旗標:v71 9 / v73 7 / v74 5 / v78 6 / v83 5 / v85 5(與 tier-1 品質史同向)。
- `og_v85_self18.json`、`v85_tails_selfflags.png`(紅 = tier-1 旗標,黃 = self 旗標,藍底 = 曝光 H)。
