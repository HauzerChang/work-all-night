# audit_440 — (i2j) AC5g oh 偏移格網 / tile 級 delta

- `calib.sh`(由 audit_439/calib3.sh 改,O/OHA 可設)→ `calib_g0.txt`(= 439 all30_12 重現)、`calib_g06*.txt`、`calib_g048*.txt`:r1/r2 偏移格網 ± support-q。
- `calib_keep.sh`(n=1,2,3,8 保留每案 og/oh)+ `global_neg.py`/`global_keep.sh`(全件無害擾動 16 例)→ /tmp/c440k。
- `rescore.py` → `rescore.txt`:格網 × tol × dmargin;`rescore2.py` → `rescore2.txt`:tol vs tile 級 d 規則(選 d .08)。
- `global_neg.sh` → `global_neg.txt`(r5 初版 9 例)、`global_t1.txt`:tier-1 AC5g 在全件擾動下 7/16 翻紅。
- `oh_v85_all.json`:v85 REF oh(`--all-tiles`,給 `--oh-dd`)。
