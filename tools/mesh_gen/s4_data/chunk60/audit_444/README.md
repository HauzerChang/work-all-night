# audit_444 — (i5) setup 可見「烤入髮絲」裁定:是尾巴自身毛緣,不是髮絲(chunk 444)

重現(v85 quick 先跑,`Q=/tmp/q85`):
```
D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v85/layers_final
python tools/mesh_gen/s4_flagfill_mask.py $L $(ls /tmp/q85/v85/*/fr/exp.npz|paste -sd,) $(ls /tmp/q85/v85/*/ac5t_r.json|paste -sd,) /tmp/q85/b444/mask.png 0.25 bake   # tiles 160 px 777
python $D/audit_444/i5_census.py $L /tmp/q85/b444/mask.png /tmp/q85/v85 $D/audit_444/census.json      # setup 可見 752(上層覆蓋 0)
python $D/audit_444/i5_classify.py $L $D/audit_444/census_vis.npy $D/audit_444/classify.json          # hair 6 / fur 675 / dark 71
python $D/audit_444/i5_dark.py $L $D/audit_444/census_vis.npy $D/audit_444/dark.json                  # 暗 63% 在 α 邊 3px 內
python $D/audit_444/i5_sheet.py $L /tmp/q85/v85 $D/audit_444/census_vis.npy $D/audit_444/sheet_v85.png
```
- `bake_mask_v85.png`:v85 的 bake 遮罩(777px;v64 當時 1283 = 522 收 + 718 拒 + 雜)。
- `zoom_mask.png`:9× 原圖,綠框 = 752px setup 可見集 → 是尾尖上緣粉毛帶,不是髮絲。
- `sheet_v85.png`:原圖/tails/hair_main/hair_under/遮罩 + 5 幀。
