# rig_v59(chunk403)— (g2) 8× 時窗邊緣稽核 + 單 8× 幀髮|尾楔底墊

綁定 / 曲線 = rig_v58;layers = rig_v58 + 五個**單 8× 幀**顯示底墊 `hair_under3j/k/l/m/n`(hair_under 以 8× 密幀反推延伸的差集)。
時窗 = 該 8× 幀 ±半格(全落在 4× 格點之間)→ 常規 24/12 幀與 4× 密幀在楔區 ≤3px 差(他處 = atlas 重排 ±1 LSB),setup 逐位元同。

| 件 | 動畫 | 8× 幀 | 時窗 | px | 8× core 該幀 |
|---|---|---|---|---|---|
| 3j | Tail_Swish | k103 | [1.06781, 1.07802) | 78 | 61→61(f13 背景口袋,無效但無害) |
| 3k | Idle | k63 | [1.95322, 1.98428) | 191 | 77→4 |
| 3l | Head_Tilt | k99 | [1.23135, 1.24365) | 156 | 47→21 |
| 3m | Arm_Sway | k115 | [1.43135, 1.44365) | 193 | 66→18 |
| 3n | Arm_Sway | k127 | [1.58135, 1.59365) | 203 | 84→17 |

## 做法
1. `window8.sh <v58 cfg> <v57 cfg> <rt> <out>`:8× 渲染 + `s4_window_edge.py`(AC3w)→ v58 全部時窗邊緣 ✅,但揭露單 8× 幀尖峰。
2. 8× work 目錄(spine/fr=frD/verts_all.json 8×)→ `s4_tail_extend.py --frames <k>`(同 v58 參數)→ `s4_split_ext.py`。
3. 新件 8× 外漏(`s4_underlay_leak --ref v58 8×`)四動畫 × 5 件全 0。

目視 `cmp_v58_v59_8x.png`(上 v58、下 v59,洋紅 = 透明)。

## 重現
`bash rig_v59/window8.sh rig_v59/cfg_final.json rig_v58/cfg_final.json <rt> /tmp/w8`;全閘:`rig_v58/all4.sh final <rt> /tmp/w58 /tmp/none`(事後 checkout rig_v58/eval)→ `rig_v59/all4.sh final <rt> /tmp/w59 /tmp/w58` → `s4_gate_table.py rig_v58/eval/final rig_v59/eval/final`。
