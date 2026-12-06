# rig_v27(chunk364)— 右袖下緣三方角點反綁 chest + builder 權重正規化 + 錨鄰居稽核

layers / rest_fg 不變(沿用 `rig_v25/layers_final`、`rig_v25/rest_fg_v25.png`),只改 cfg 綁定 + builder 精度。

- **r1**(棄)rest_sleeve_r y=520 tails_r 錨 strength 0.35→1.0:sleeve|tails_r 1.5–2.1→0.03,但 sleeve|rest_torso 角 (331,520) 0.8–1.1→**2.2–3.2**(滑移轉移)。
  角點是 chest(rest_torso)/arm_r(袖)/tails_r(毛)三方交會,袖下緣只能跟其中一個。
- **r2** 反綁:袖下緣 y=520 錨改 **chest**(s20,strength 1)+ rest_tails_r 轉零骨鏈 mesh(anchor tails_r,grid 8),上緣 y=520 x331–449 線錨 **chest** s20
  → 三件在角點同一 chest 場:sleeve|tails_r ≤0.143、sleeve|rest_torso ≤0.063;AC8 rest_tails_r r 0.76–1.25 ✅。
- **r3/final** + cfg `weight_renorm: true`(builder 權重 round 後 Σw==1):r2 setup 像素差 13 的根因是 round(4) 殘差 ~1e-4 × 骨世界座標 ~600px → 頂點偏 0.04px;
  正規化後「改權重 → setup 頂點差」= **0**(v26+renorm vs r1+renorm vs r3 實測 ≤6e-14)。對原圖 setup 誤差 mean 0.5915→0.5852。
- **r4**(棄)hair_front_right 下緣斜切 chest 錨 0.3→1.0(s25):HT hfr|rest_torso 2.5→1.13,但 **AC8 HT r_min 0.348 ❌**(頭傾時髮下緣被釘死壓扁)→ 真衝突,綁定無解。

| | AC11c(nat) I/HT/A/S | sl\|tails_r | sl\|torso | 其他 |
|---|---|---|---|---|
| v26 | 5/6/5/5 | 1.46–2.11 | 0.79–1.14 | 全過 |
| r1 | 4/5/4/4 | 0.03 | **2.2–3.2** | 轉移 → 棄 |
| r2 | 3/4/3/3 | ≤0.143 | ≤0.063 | 全同;setup 像素差 13(41px,次像素) |
| r3/final | **3/4/3/3** | ≤0.143 | ≤0.038 | 全同 v26;AC9c(REF v26)max 2;頂點精確 |
| r4 | 3/4/3/3 | — | — | AC8 HT ❌ → 棄 |

錨稽核 `s4_anchor_audit.py`(run.sh 已加):final 20 錨 0 STALE(sleeve_left arm_l 點集 = SELF 內部釘選)。
`eval/final/` 全套;`eval/r*/` 只留 census/ac9c;`eval/cmp_corner_v26_v27_Arm_Sway.png`(上 v26、下 v27,f00/07/13/19)。

一鍵:先 `bash tools/mesh_gen/s4_data/chunk60/rig_v26/all4.sh final <rt> /tmp/w26 /tmp/none` 再 `bash tools/mesh_gen/s4_data/chunk60/rig_v27/all4.sh final <rt> /tmp/w27 /tmp/w26`。
