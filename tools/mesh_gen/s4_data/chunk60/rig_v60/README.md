# rig_v60(chunk404)— (c) AC1b no_under setup 錯色塊還原

綁定 / 曲線 / 時窗 = rig_v59;layers = rig_v59 + `s4_setup_restore.py` 三處修正(setup 只差 240px,其餘逐位元同):

| 塊 | 件 | 修法 | px |
|---|---|---|---|
| (205,441) | pocket_under(靜止底墊) | rgb:寫回原圖暗折線 | 130 |
| (99,421) | tails_mass | rgb:寫回原圖 | 24 |
| (218,389) | sleeve_left(擺動前件) | under:袖外緣剪掉(α→0)、原圖暗縫 + 1px 墊移到 skirt | 86 剪 / 92 墊 |

## 輪次
- r1 rgb(sleeve+pocket):setup AC1b 2→0;r2 + tails:thr30 3→0;**全閘 AC12d sleeve_left 26→58 ❌**(暗縫跟袖擺 = v39 教訓)。
- r3 sleeve 改 under 模式:AC12d **26→18**、AC1b 0/0,**366 共同項 0 回歸**(含 AC1m/AC1m_r、AC3d 4× 逐值同)。

目視 `cmp_setup_src_v59_v60.png`(左原圖、中 v59、右 v60)。restore 報告 `restore_r*.json`(r1 的 sleeve 改色已被 r3 取代)。

## 重現
從 v59 layers:`s4_setup_restore.py <L> <v59 Idle fr> rig_v59/eval/final/Idle/ac1b30.json --slots pocket_under` →(重渲後)`--slots tails_mass` → `--slots sleeve_left --under sleeve_left=skirt`(fr 均用 v59 setup 渲染即可,三塊互不重疊)。
全閘:`rig_v59/all4.sh final <rt> /tmp/w59 /tmp/none`(事後 checkout rig_v59/eval)→ `rig_v60/all4.sh final <rt> /tmp/w60 /tmp/w59` → ac1m 兩版(依序)→ cp ac1m.json → `s4_gate_table.py rig_v59/eval/final rig_v60/eval/final`。
