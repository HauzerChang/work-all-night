# rig_v58(chunk402)— (g) 密幀反推修取樣間隱藏楔

綁定 / 曲線 = rig_v57;layers = rig_v57 + 六個**幀相依顯示**底墊件 `hair_under3d/e/f/g/h/i`(hair_under 以**密幀**反推延伸的差集)。
時窗(cfg `slot_vis`)全部落在兩個常規取樣時刻之間 → 24/12 幀渲染在 cluster B 逐位元同(他處 ≤12px/幀 = atlas 重排邊差),只有密閘看得到改善。

## 做法
1. `dense_work.sh <v57 all4 W/final> <DW> <rt>`:四動畫密渲染(Swish/HT/Arm 96、Idle 48,PER_SLOT)+ 密幀 verts_all.json → 可直接餵 `s4_tail_extend.py --frames`。
2. `build.sh <DW>`:分組反推(bbox 20,290,150,370、seam-close 15、close-excl-self、min-dbg 4、k 4、grow 1)→ `s4_split_ext.py` 拆件。
3. 時窗(dense t:Swish f/48、HT/Arm f/40、Idle f/16):
   | 件 | 動畫 | 密幀 | 時窗 | px |
   |---|---|---|---|---|
   | 3d | Tail_Swish | 40–43 | [0.8433, 0.905) | 483 |
   | 3e | Tail_Swish | 21–22 | [0.4267, 0.47) | 383 |
   | 3f | Tail_Swish | 10–12 | [0.1983, 0.245) | 200 |
   | 3g | Idle | 24–26 | [1.5225, 1.70) | 237 |
   | 3h | Head_Tilt | 52–54 | [1.315, 1.39) | 310 |
   | 3i | Arm_Sway | 49–51 | [1.215, 1.29) | 226 |

## 結果(密閘,REF = v57)
| 動畫 | 密 core Σ | hidden_max | AC3d / AC14d |
|---|---|---|---|
| Tail_Swish | 2125→**1548** | 239→**83**(只剩 f93/94 尾間天然縫、f11 (31,326) 背景口袋、f3 25) | ✅/✅(worst_inc 5) |
| Idle | 185→176 | 43→**0** | ✅/✅ |
| Head_Tilt | 561→485 | 78→**0** | ✅/✅ |
| Arm_Sway | 359→275 | 43→**0** | ✅/✅ |

全閘表 `gate_table_v57_v58.json`:**278 共同項 0 回歸** + 48 新項(AC14u/AC14d × 6 新件 × 4 動畫)全 ✅;AC1m/AC1m_r 四動畫 ✅;setup 逐位元同。
目視 `cmp_v57_v58_dense.png`:上 v57、下 v58;欄 = Swish d21/d22/d41/d42/d11、Idle d25、HT d53、Arm d50(洋紅 = 透明)。

## 不修(記錄)
- Swish 密 f11 (31,326) 65px:setup 透明(x<33)背景區被尾巴圍成口袋 = 背景口袋(同 f13 x≈31 教訓)。
- Swish 密 f93/94 (114,407):f16–17 尾間天然縫(v56 已判)。

## 重現
`rig_v57/all4.sh final <rt> /tmp/w57 /tmp/none`(事後 `git checkout -- rig_v57/eval`)→ `bash rig_v58/dense_work.sh /tmp/w57/final /tmp/dw57 <rt>`
→ `bash rig_v58/build.sh /tmp/dw57`(逐位元重現 layers_final 已驗)→ 把 /tmp/dw57/<A>/fr symlink 成 /tmp/w57/final/<A>/frD<N>(REF 密快取)
→ `rig_v58/all4.sh final <rt> /tmp/w58 /tmp/w57`(含 dense)→ `rig_v58/ac1m.sh rig_v57/cfg_final.json /tmp/w57/final <rt>` → `rig_v58/ac1m.sh rig_v58/cfg_final.json /tmp/w58/final <rt> /tmp/w57/final`
→ `python tools/mesh_gen/s4_gate_table.py rig_v57/eval/final rig_v58/eval/final`。
