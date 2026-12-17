# rig_v80(chunk432)— final

= rig_v79 + **setup 可見封閉針孔 ≤3px 歸前件**(`s4_pinhole_reown --visible-only --max 3`,sleeve_left 除外),39px:
sash_train 22、pocket_under 5、head 3、hair_main 3、hfl 1(STATE 遺留 (256,149))、hand_left 1、hair_under 2、hair_under2 2。
綁定/曲線同 v79。重建:`bash tools/mesh_gen/s4_data/chunk60/rig_v80/build.sh`。

| 項 | v79 | v80 |
|---|---|---|
| setup 合成 | — | **0px** 變化 |
| 全閘 (REF v79,`audit_432/fullgate_r2.sh`) | — | **379 項 0 回歸**、AC1m 4/4(setup_max 0) |
| AC5t_r Idle/HT/Arm/Swish | .104/.085/.067/.048 | .105/.085/.067/.049(旗標數全同,分母) |
| 變化區相鄰幀閃爍 ΔLab(full 渲染) | 15.36/12.99/11.31/11.07 | **15.24/12.83/11.20/10.89** |
| AC12v sleeve|tails 帶 vote | .611 | .611(r1 含 sleeve 版 .701 ❌ → 排除) |

r1(含 sleeve_left 14px)全閘只 AC12v/AC12v_wide 回歸 = P 參照飢餓,證據在 `audit_432/r1_c2/`。見 `knowledge/s4-pinhole-visible-census.md`。
