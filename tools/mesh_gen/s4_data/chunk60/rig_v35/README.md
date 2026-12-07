# rig_v35(chunk373)— rest_* 下件異件碎塊歸位(s4_foreign_island `--rest-in`)

layers = `rig_v33/layers_final` + `build.sh`(`s4_foreign_island.py --rest-in rig_v25/rest_fg_v25.png --rest-out rest_fg_v35.png`);
cfg_final = v34(= v33)只換 `layers` 與 `rest_fg`。bones/動畫/綁定不變。

## 改動
- `s4_foreign_island.py`:
  - `--rest-in/--rest-out`:S 為 rest_*(不在 manifest,共用一張 898×460 rest_fg)時也做 O-over-S 搬移,寫回新 rest_fg。
  - 修 fixed-point bug:O 失去碎塊後 `foot(O)` 重算(r1 漏:leg_left 1px 搬走後,同像素上層 sash_train 1px 仍判 S=leg_left → 下一輪 AC12g 剩 1px)。
- run.sh 加 **AC12g_r**(`--dry --rest-in <cfg rest_fg>`,門檻 ≤4px)。

## 搬移(margin 0.8,chunk369 校準值)
| O | S | px | dS | dO |
|---|---|---|---|---|
| tag_pendant | rest_torso | 41 | 9.4 | 74.1 |
| hair_main | rest_head | 6 | 27.9 | 51.0 |
| choker | rest_torso | 1 | 17.7 | 37.1 |
| leg_left → sash_train | tails_mass | 1+1 | 3.2 | 10.3 / 43.7 |
margin 敏感度(dry):0.3 → 只 tag_pendant 41;0.5 → 44;0.8 → 50;1.0 → 101。tag_pendant 島穩健(dS/dO 0.13),其餘小島隨 margin 變。

## 輪次
| 輪 | 內容 | AC12g / AC12g_r(四動畫) | 其他閘 | 結果 |
|---|---|---|---|---|
| r1 | `--rest-in` 搬 rest_* 碎塊 | 1 / 1(sash_train 1px 殘) | 全同 v34;setup diff>8 = 0 | 殘 1px |
| r2 | foot(O) 重算修 fixed-point | **0 / 0** | 全同 v34(AC9c 0、錨 24/0、AC11r 0、AC3p 26/100/45/312、AC14u 同) | **final** |
| r3 | 變化定位驗證(`eval/v35_localized.json`) | — | setup 差 2px(>0,皆 ≤8 AA);每幀差 39–150px,主塊在 4 個島位置(tag 73–80、hair 9–13);離島 >25px 的 1–5px 散點(腿/尾下緣)= atlas 重排取樣差 | ✅ |
目視 `v34_vs_v35_islands.png`(4× 綠底;tag_pendant 左緣 / 耳後):差異細小,4× 下肉眼不明顯 —— 本版價值是量化閘歸零,非可見修補。

## 重現
`rig_v34/all4.sh final <rt> /tmp/w34 /tmp/w33` 後:`bash tools/mesh_gen/s4_data/chunk60/rig_v35/build.sh` → `bash tools/mesh_gen/s4_data/chunk60/rig_v35/all4.sh final <rt> /tmp/w35 /tmp/w34`。
