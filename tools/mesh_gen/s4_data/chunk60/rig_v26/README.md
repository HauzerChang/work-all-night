# rig_v26(chunk363)— 綁定修正:stale head 錨移除 + skirt/belt 零骨鏈 mesh 鄰 rest_torso 邊綁 chest

layers / rest_fg 不變(沿用 `rig_v25/layers_final`、`rig_v25/rest_fg_v25.png`),本版只改 cfg 綁定(setup 位元差 ≤1)。

- **r1** rest_torso `anchor2 head pts (262–276,215)` 移除:chunk356 為下巴框裁加的錨,但 v25 把頸下胸口改歸 sleeve_left 後,
  這段已不鄰 head(rest_torso|head 鄰邊只剩 1px),改鄰 chest 綁的 sleeve_left → rest_torso 上緣跟頭動、對 sleeve x=261 滑 3.9(Head_Tilt)。
- **r2** skirt 轉零骨鏈 mesh(anchor skirt,grid 8),右緣 x=326 y359–520 線錨 chest s25:skirt|rest_torso 2.0–2.75 → 0.75–1.07(上緣角仍 fail)。
- **r3** + 上緣 y=359 x264–292 線錨 chest s15 → 0.17–0.23 ✅。
- **r4/final** belt 轉零骨鏈 mesh(anchor hip,grid 6),鄰 rest_torso 邊點(129 px,setup 鄰接計算)pts 錨 chest s15:belt|rest_torso 0.57–0.91 → ≤0.03。

| | AC11c(nat) Idle/HT/Arm/Swish | AC11c_raw | 其他閘 |
|---|---|---|---|
| v25 | 7/9/7/7 | 10/12/10/10 | 全過 |
| r1 | 7/8/7/7 | 10/11/10/10 | 全同 v25 |
| r2 | 7/8/7/7 | 10/11/10/10 | skirt slip ↓ 但上緣角仍 fail |
| r3 | 6/7/6/6 | 9/10/9/9 | 全同;skirt AC8 r 0.855–1.148 |
| r4 / final | **5/6/5/5** | **8/9/8/8** | 全同;belt AC8 r 0.90–1.10;AC9c(REF v25)max 塊 2;setup 差 ≤1 |

每輪除目標對外,所有 census pair slip 變化 ≤0.15(無轉移)。`eval/r*/` 只留 census/ac9c json;`eval/final/` 全套;`eval/cmp_skirt_v25_v26_Arm_Sway.png`(左 v25、右 v26)。

一鍵:先 `bash tools/mesh_gen/s4_data/chunk60/rig_v25/all4.sh final <rt> /tmp/w25 /tmp/none`(AC9c 步因無 REF 失敗可忽略)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v26/all4.sh final <rt> /tmp/w26 /tmp/w25`。
