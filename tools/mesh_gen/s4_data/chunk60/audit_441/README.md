# audit_441 — (i2k) tier-1 AC5g 相對 REF(`s4_ac5g_rel.py`)

- `collect.sh` → /tmp/c441:tails_mass `--dump`;全件無害擾動 16 例(audit_440/global_neg.py)、n1/2/3/8 band 90/45/30 + 雜訊/原樣、v71/v73/v74(v85 bc 遮罩;幾何同 cfg,只差 layers)。
- `holdout.sh` + `global_neg2.py`(加 brightm4/gamma105/sat95/blur06/jpeg85/resize90/95/mixed)→ /tmp/c441h:新 seeds 5–9、n5。
- `rescore.py <dir>`(D × K × G 掃描)→ `rescore_train.txt`、`rescore_holdout.txt`、`rescore_union.txt`(union = 兩者,hold-out 加 `h.` 前綴)。
- `allparts.sh` → `allparts.txt`:全件 dump × boot_right/tails 全件擾動 + boot_right 小注入(B16)。
- `ac5g_v85_dump.json`:v85 REF(全 z>0 件,`--dump`;非 all_tiles 欄位 = `s4_ac5g_gate.sh` 輸出)。
