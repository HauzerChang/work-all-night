# rig_v47(chunk385)— (k) AC5p 平塊紋理閘 + 紋理注入修補

綁定 / cfg 參數 = rig_v46;只換 layers(`build.sh` 逐位元重現 `layers_final`,已驗 REPRO_OK)。

## (k) AC5p:`s4_flat_patch.py`
AC5t 用全件可見區當參考、看全件 flag 比例 → 被稀釋,且全件天然平區(白毛)本身也 flag;AC5w/AC5x 只看色。
AC5p 看「同色鄰域的紋理」:曝光 H 每 12px tile,`ratio = median(E_tile) / median(E_ref)`,
E = sqrt(box9(hp²))(hp = Y − Gauss σ1.5,同 AC5t),ref = ring(距 V 最近 + pad 48)內、與 tile 均色 ΔLab ≤ 15 的本件 V 像素(≥60)。
平 = ratio < k;k = min(0.5, 天然 p2)(每件,種子 crc32(slot) → 子集執行 k 不變)。
**AC5p** = 每件 平 tile 率 ≤ 6%(3× 天然 2%)且最大平塊 ≤ 576px(4 tile);tiles < 10 只看塊。

校準(`--calib`;負 = V 內挖洞 r20/28(細件 r10/14)洞心 tile 原像素,正 = 同洞 TELEA / 均色填):
| 版本 | 問題 | 修法 |
|---|---|---|
| c1 | 洞 r10/16 全洞取中位 → 洞緣階梯進 box9 → 均色填召回 0.28–0.8 | 量洞心內核 |
| c2 | rng 全件共用 → 子集執行 k 漂移(tails 0.358↔0.5) | 每件 crc32 種子、n 80、k 取 p2 |
| c3 | 洞心內核 ~300px ≠ 真 tile 144px(尺度不符) | 洞心 12×12 方塊 = 真 tile 同幾何;細件退小洞 |
c3:負旗標 = 2–2.5%(定義);均色填召回 0.9–1.0(15 件),TELEA 0.6–1.0(leg_left 0.0:TELEA 在腿上留梯度,非平)。

真資料(同 v46 曝光):
| 版本 | tails_mass rate / blob | boot_right rate / blob | skirt | AC5p |
|---|---|---|---|---|
| v45 | 0.138 ❌ / 851 | 0.239 ❌ / 600 | 4/8 tile, 385 | ❌ |
| v46 | 0.145 ❌ / 1088 | 0.239 ❌ / 600 | 同 | ❌(v46 只修色,方斑紋理未動) |
| **v47** | **0.008 ✅ / 114** | **0.021 ✅ / 134** | 同(tiles<10,塊 385 ≤576) | **✅** |
目視(`ac5p_look`):tails 袖下 patch_fill 方塊狀平淡淡紫/灰塊 = 真問題;boot_right 長條平黑(chunk380 hidden_flat_fix 遺留)。

## 修補:`s4_hf_inject.py`(紋理注入)
保留補料低頻(σ2.5 LP → AC5w/AC5x 色判據不動),每連通塊搜位移(≤140px、步 3)使整塊落 V 內,
代價 = ΔLab(LP 均色)+ ew × max(0, 0.8 − 來源 E 比);out = LP(補料) + HF(來源);羽化 3px;→ `s4_hidden_merge` α≥250。
| 輪 | 內容 | AC5p tails / boot | 結果 |
|---|---|---|---|
| r1 | AC5p 旗標外擴 4px 注入(tails 8065px、boot 2009px,ew 8) | 0.008 ✅ / 0.085 ❌(boot 主塊選到 E 0.30 的平來源) | 部分 |
| r2 | boot 殘旗標再注入 ew 40(812px,來源 E 1.26) | 0.008 / 0.021 ✅ | final |
| r3 | 全閘 all4(REF = v46 渲染)+ AC1m + 閘表 | 220 項 **0 回歸**(新增 AC5p ✅);setup.png ×4 動畫逐位元同 | **final = rig_v47** |

副作用(非閘):AC5w Σw 1474→1557、p40 Σw 2217→2307(worst 10 / 25 不變);AC5x Σw 27039→27093(worst 33 不變)。
動作幀變化:Tail_Swish 最大 f08 5548px、Arm_Sway f10 1653(`cmp_v46_v47.png` 上 Tail_Swish f08 / 下 Arm_Sway f10:v46 | v47 | 差)。

## 重現
`rig_v46/all4.sh final <rt> /tmp/w46 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v46/eval`**)→ `cp -r /tmp/w46 /tmp/w46ref`
→ `bash rig_v47/build.sh /tmp/w46/final` → `rig_v47/all4.sh final <rt> /tmp/w47 /tmp/w46ref`(`NODE_PATH=$(npm root -g)`;~5.5 分)
→ AC1m:`bash rig_v42/ac1m.sh rig_v46/cfg_final.json /tmp/w46/final <rt>`;`bash rig_v42/ac1m.sh rig_v47/cfg_final.json /tmp/w47/final <rt> /tmp/w46/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v46/eval/final rig_v47/eval/final`。
