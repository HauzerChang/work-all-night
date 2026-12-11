# rig_v53(chunk392)— (t) 「同帶參照 → 靜默略過」稽核:AC5p knn 退路 + 揭露平塊 HF 注入

綁定 / cfg 參數 = rig_v52;只換 layers(`build.sh`:flat_patch --fallback knn 遮罩 → hf_inject ew40 split24 radius260 → hidden_merge α≥250)。

## 稽核(t)
AC5p(`s4_flat_patch.py`)每 tile 只拿 ring 內「與 tile 均色 ΔLab ≤ 15」的本件 V(≥60 個)當能量參照,不足 → `ratio=None` → **靜默略過**。
- 色偏掃描 `s4_ref_skip_audit.py`(tails_mass 36×36 純色塊 ×12,δ = 0…60;`audit/r1_none.json`):
  舊 AC5p 召回 δ≤12 1.0 → δ16 0.92 → δ20 0.67 → δ30 0.33 → δ60 0(skip 率同步 0→1.0)= **非單調**;AC5w 從 δ20 起才接手,聯集 δ20 只 0.83。
- 更大的發現:v52 真資料 **tails_mass 87/322 曝光 tile 是 noref**(不是色偏:dmin 中位 3,是 ring 內同色像素 <60,袖下深處/暗縫)。`ac5p_noref_tiles_v52.png`(藍 noref、紅 = 'all' 退路判平)。

## 退路(三版)
| 版本 | 色偏召回 | 天然 FP(nat_fb,各件) | v52 結果 |
|---|---|---|---|
| none(舊) | δ30 0.33、δ60 0 | — | ✅(盲) |
| all(ring 全 V,不限色) | 全 1.0 | **≤0.37**(leg_left)、tails 0.069 | ✅ 但紅 tile 多為暗縫天然平 → **負結果**(亮毛能量當參照偏高) |
| **knn**(色距最近 60 個 V) | 全 1.0(δ60 0.92) | **≤0.037**(tails 0.013) | ❌ tails 塊 795 @ (228,312) |

knn 的 k 仍由舊同色天然分布定(`--fallback` 不影響 k;`--fallback none` 結果與 committed v52 ac5p.json 逐值同)。

## 真缺陷 → 修補
`ac5p_knn_blob_v52.png`:(228–262, 312–360) 袖下右緣灰紫**平滑漸層**,鄰旁是毛紋 → 真平塊(舊 AC5p 盲)。
| 輪 | 修法 | 結果 |
|---|---|---|
| r4 | hf_inject ew40(整塊搜尋) | 主塊 1477px `src null`(整塊放不進 V)→ blob 795 ❌ |
| r5 | + `--split 24`(大塊依格切) | 右緣格位移撞 radius 140 → 仍 null,blob 700 ❌;split16/r140 646 ❌ |
| r6 | split 24 + **radius 260** | 全格有源;AC5p_knn tails 4 tile / blob 198 ✅(split16/r260 也 ✅ 143,選 24 = 格少接縫少) |

## 驗收
all4(REF = v52)+ AC1m(ref v52 code)→ `gate_table_v52_v53.json`:**227 項 0 回歸**(+All/ac5p_knn ✅)。
AC5x Σ 1275→1329、AC5b Σw 592→632(都過)、AC5v margin 0.115→0.134、AC5v_t8 0.078→0.106。
setup ×4 **逐位元同**;動作幀差 >8 最多 454px(Tail_Swish f08,尾尖與髮之間暗縫加了細紋,`cmp_v52_v53.png`)。

## 重現
`rig_v52/all4.sh final <rt> /tmp/w52 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v52/eval`)
→ `bash rig_v53/build.sh /tmp/w52/final /tmp/b53` → `rig_v53/all4.sh final <rt> /tmp/w53 /tmp/w52`(`NODE_PATH=$(npm root -g)`)
→ AC1m:`bash rig_v42/ac1m.sh rig_v52/cfg_final.json /tmp/w52/final <rt>`;`bash rig_v42/ac1m.sh rig_v53/cfg_final.json /tmp/w53/final <rt> /tmp/w52/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v52/eval/final rig_v53/eval/final`。
稽核:`python tools/mesh_gen/s4_ref_skip_audit.py <layers> /tmp/w52/final --exp-cache /tmp/w52/final/expc_ac5w --p-json rig_v52/eval/final/All/ac5p.json --w-json rig_v52/eval/final/All/ac5w.json --src assets/jiuwei_yanlian_char_crop.png --slots tails_mass [--p-fallback none|all|knn]`。

## chunk393 追記(u):AC5x_ring(不換版)
AC5x 高斯參照在深 H(離 V >~30–50px)`ok=False` 靜默略過,AC5w 又把像原圖的交給 AC5x → 深處異色蓋件拷貝兩閘皆盲(合成召回深度 ≥32 為 0)。
`s4_exposure_census.py --fallback ring` 修;v53 真資料結果逐件同 → `all4.sh` 末行加 AC5x_ring、`eval/final/All/ac5x_ring.json`;`gate_table_v53_u.json` 228 項 0 回歸。稽核資料 `audit_u/`;見 `knowledge/s4-mimic-depth-audit.md`。
