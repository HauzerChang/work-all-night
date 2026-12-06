# rig_v28(chunk365)— 權重場複製錨 `copy_from`:下層件在切邊繼承上層件權重

layers / rest_fg 不變(沿用 `rig_v25/layers_final`、`rig_v25/rest_fg_v25.png`),基底 `rig_v27/cfg_final.json`,只加 anchor2 `copy_from`。

**問題**:hair_front_right(hfr)是 SAM 框裁,右下角是直角框 —— x=351(y189–203)+ y=204(x331–351);框外頭髮在 rest_torso(chest)。
Head_Tilt 頭傾、胸靜止 → hfr|rest_torso slip 2.5。chunk364 r4 證明把 hfr 下緣釘胸會壓扁(AC8 r_min 0.35)。
**解**:反過來讓**下層件**跟上層件:builder 新 anchor2 `{"copy_from": "<上層 slot>", "pts": [...], "s_scale": s, "strength": k}` ——
下層頂點在切邊 pts 的 s_scale 內,權重向量換成「上層件在最近切邊點的權重(上層頂點 IDW k=4 內插)」,smoothstep 漸回本件權重。
Spine 加權頂點對權重線性 → 同 setup 位置同權重 = 同變形 → 切邊滑移 ≈0。上層件須先於本件建(cfg chains 順序)。

| 輪 | 內容 | AC11c(nat) I/HT/A/S | HT hfr\|torso | HT hfr\|ear | HT head\|ear | AC8 | 結果 |
|---|---|---|---|---|---|---|---|
| v27 | — | 3/4/3/3 | 2.51 | 2.01 | <0.5 | ✅ | REF |
| r1 | rest_torso copy s20 + earrings copy s12(head 錨後套) | 2/3/2/2 | <0.3 | 0.73 | 1.08 | ✅ | 袖角 rest_sleeve_r\|torso 0.61(s20 漏到 y=218) |
| r1b | s30 / s16 | 3/4/3/3 | — | 0.60 | 1.60 | ✅ | 袖角 1.5 → 棄 |
| r2 | rest_torso s12;earrings copy 先套、head 錨 s8 後套 | 2/2/2/2 | 0.50 | 0.85 | 0.61 | **earrings HT ❌ 0.551** | 棄 |
| r2b | s14 / s8 / head s6 | 2/2/2/2 | 0.41 | 1.03 | 0.94 | earrings HT ❌ | 棄 |
| r3/r3b | + hfr 左緣 x=326 earrings 錨改 head | 2/3/2/2 | 0.52 | 1.2–1.6 | — | earrings/hfr ❌ | 棄 |
| r4/r4b | + 移除 hfr 下緣 chest 斜切錨(交給 copy) | 2/2/2/2、2/3/2/2 | 0.53 | 0.8–1.5 | 0.6 | hfr/earrings HT ❌ | 棄 |
| **r5/final** | rest_torso copy s12 + earrings copy s12(head 錨後套,head 錨不動) | **2/3/2/2** | 0.50 | 0.73 | 1.08 | ✅ 全 | **final** |
| r5b | earrings copy strength 0.7 | 2/4/2/2 | 0.50 | 1.12 | 0.82 | ✅ | 棄 |

耳飾條(x 319–325,夾在 head x=318 框裁與 hfr x=326 框裁之間)= head 與 hair_fr 兩個不同運動夾一條 8px 窄件,
copy 與 head 錨不論先後/強度都只是把 slip 在兩側之間搬動(Σ ≈1.8),窄件 AC8(area ratio)先破 → 綁定已到極限,下一步只能改像素(耳飾條併入 head 或 hfr)。

final:其他閘四動畫與 v27 全同(AC13f Arm mean 4.6→4.5);AC9c(REF v27)max 1;setup 與 v27 像素差 0;錨稽核 22 錨 0 bad。
`s4_anchor_audit.py` 支援 copy_from(稽核「來源件仍相鄰」;合成錯來源 fox_ears → STALE ✅,final 0)。
builder 改動回歸:v27 cfg 重建 JSON 與舊版逐位元相同。

`eval/final/` 全套;`eval/r*/` 只留 census/distort/ac9c;`eval/cmp_hfr_v27_v28_Head_Tilt.png`(上 v27、下 v28,f00/04/08/16/20)。
`edges_v27_HT.json` = v27 final Head_Tilt census `--edges-out`(copy 錨 pts 來源)。

一鍵:先 `bash tools/mesh_gen/s4_data/chunk60/rig_v27/all4.sh final <rt> /tmp/w27 /tmp/w26`(REF;需先 v26)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v28/all4.sh final <rt> /tmp/w28 /tmp/w27`。
