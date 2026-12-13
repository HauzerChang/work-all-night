# rig_v61(chunk405)— (c2) AC1b 更嚴尺度:來源分類 + 無 median 補料掃描

綁定 / 曲線 / 時窗 = rig_v60;layers = rig_v60 + `s4_setup_restore.py` 兩段(setup 與 v60 差 208px;角色內 max_c 色差均值 0.180→0.148)。

| 段 | 來源 | 內容 | px |
|---|---|---|---|
| r1 | thr25/min12 AC1b 9 塊 → `s4_blob_origin` 7 fill | tails_mass ×4、tag_pendant、pocket_under rgb 寫回;sleeve_left (215,421) under→skirt | 141 + 26 剪 / 32 墊 |
| r4/r5 | `--scan --thr 30 --occl-px 2`(無 median) | choker、hand_left、boot_left、hair_front_left、tag_pendant、tails (68,339) rgb 寫回 | ~47 |

## 輪次
| 輪 | 內容 | 結果 |
|---|---|---|
| r1 | 來源分類 + 7 fill 塊寫回 | setup thr25 9→2(剩 head 臉緣 edge_mix 天然)、thr30/40 0 |
| r2 | v60 REF all4 + ac1m | **366 共同項 0 回歸** |
| r3 | 無 median scan thr30 全部寫回(202px,含 tails 遮擋輪廓暗線) | **AC5t ❌ Idle/HT/Arm(crack 6→14)、AC5h Arm ❌** → 撤回(`restore_r3_scan_REVERTED.json`) |
| r4 | scan 加 `--occl-px 2`(距本件被蓋區 ≤2px 不寫回)→ 53px | AC5t Idle 0.156 ❌(gate 0.141):(102,414) 淡點寫回讓 neg p98 Er_hi 1.823→1.788 |
| r5 | 只撤 (102,414) 6px | **366 共同項 0 回歸 + 8 新項(AC1bo/AC1f ×4)✅**;AC5t 0.125/0.101/0.094/0.081;AC12d 18;AC3d worst_inc 0;AC1m/AC1m_r ✅ |

新閘(run.sh 末三行):AC1bo(thr25 塊來源分類 fill = 0)、AC1f(scan thr30 occl2 最大 self_edit 塊 ≤6;v60 = 26)。
目視:`cmp_blobs_src_v60_v61.png`(r1 九塊)、`cmp_scan_src_v60_v61.png`(scan 前 8 塊,右欄 = 最終 r5;tails 遮擋輪廓暗線刻意保留提亮)。

## 重現
`rig_v60/all4.sh final <rt> /tmp/w60 /tmp/none`(事後 `git checkout -- rig_v60/eval`)→ `rig_v61/all4.sh final <rt> /tmp/w61 /tmp/w60`(~38 分)→ ac1m 兩版依序 → cp ac1m.json → `s4_gate_table.py rig_v60/eval/final rig_v61/eval/final`。
