# S4 (f2) AC-fp 足跡排除做進 AC3g / AC14u / AC14d(chunk 418)

## 問題
「移除懸浮碎屑」類修補(`s4_island_scan clear`)會讓 α 幾何閘報**假回歸**:
- **AC3g**(`s4_seam_regress`):碎屑本身被移除 → 原本 α≥128 的像素變透明,落在 close9 內 → 記為「新縫」。
- **AC14u / AC14d**(`s4_underlay_leak` / `s4_dense_gate`):碎屑屬於「其他件聯集 O」→ 移除後 close15 closure 縮小 → 原本就可見的底墊被**重分類**為外漏。
chunk 414/416/417 連三輪都靠手動跑 `s4_footprint_delta` / `audit_417/ac3g_attr.py` 再寫 adjudication json 裁決。

## 做法:`tools/mesh_gen/s4_fp_zone.py`
- 足跡 fp = dilate₃ₓ₃(REF src slot α − 候選 src slot α > 0),src = build **宣告**的移除件(`--fp-src a,b` / env `FP_SRC`)。
- **有效條件**(全動畫幀):`a_out == 0`(合成 |Δα|≥64 全在 fp 內)且 `fp_px_max ≤ 600`(每幀未膨脹足跡;416/417 最大 203);
  AC14u/AC14d 再加 `u_new_out == 0`(fp 外無新可見底墊)。
- 有效 → AC3g 新縫扣掉 fp;AC14u 超量 = |cur_leak \ dilate_k(fp)| − |ref_leak \ dilate_k(fp)|(k = closure 核 15,重分類只可能發生在 fp 的 k/2 鄰域)。
- 失效 → 退回原判。原始判定永遠寫在 json `fp.raw_AC3g` / `fp.raw_AC14u` / `fp.raw_*`(gate_table 不收 `raw_` 前綴 → 不重複計)。
- 不給 `--fp-src` → 與舊版逐位元相同(v70→v71 AC3g 原始輸出重現 14/131)。

## 校準(Tail_Swish 24 幀;密幀見下)
| 例 | 說明 | 原判 | fp 版 | fp valid / 理由 |
|---|---|---|---|---|
| N1 | v69→v70,宣告 3a/3b/3c(416 手動裁決) | AC3g ❌19、AC14u hair_under ❌77 | ✅0、✅0 | ✅ a_out 0、fpmax 203、u_new_out 0 |
| N2 | v70→v71,宣告 hair_under,3b(417 手動裁決) | AC3g ❌14 | ✅0 | ✅ fpmax 60 |
| P2 | N2 + tails_mass α 侵蝕 1px(414 型正對照) | ❌105 | ❌105 | ❌ a_out 37604 |
| P3 | N2 但宣告錯件 hair_main | ❌14 | ❌14 | ❌ a_out 379 |
| P4 | N2 但只宣告 3b(3b#1 在 v71 是壓暗不是清 α) | ❌14 | ❌14 | ❌ a_out 379(fpmax 0) |
| P5 | N2,`--fp-max 30` | ❌14 | ❌14 | ❌ fp_px_max 60 > 30 |
| P6 | N2 + hair_main 3×3 打洞(在 hair_under 上) | AC3g ❌17 | ❌17 | ❌ a_out 41、u_new_out 59 |
| P1 | v71 + 清 3b#1 口袋塞子,**宣告** 3b | ❌21 | ✅0 | ✅ —— **設計上放行**(見限制) |

## 限制(重要)
- **「碎屑 vs 口袋塞子」幾何不可判**:r2 量「被釋放像素連通塊外環合成不透明比例」:碎屑 0.40–0.89、塞子 0.41/0.58,完全重疊 → 負結果。
  所以「該不該清」仍是語意決策(island_scan dyn 的 flo/dE + 目視),閘只自動化**歸因**這一步。宣告錯(把塞子宣告成碎屑)閘會放行 —— 宣告必須寫進 rig README 並附 island_scan 證據。
- 只對「純 layers 移除」有效:cfg/動畫/他件任一變更 → a_out>0 → 自動退回原判(保守)。

## 密幀(AC14d)
v69→v70 Swish D96(416 手動裁決項):原判 AC14d ❌(hair_under 超量 77)→ `--fp-src hair_under3a,3b,3c` ✅ 0(valid)。AC3d 兩版皆 ✅。
效能:dense_gate 每底墊件呼叫一次 underlay_leak → 足跡快取到 `$TMPDIR/s4_fpz_<md5>.npz`(key 含 ref/cand 路徑、srcs、首末幀 mtime),fp_max 載入後重算。

## 用法
```
FP_SRC=hair_under,hair_under3b bash rig_vNN/all4.sh <tag> <rt> <W> <RW>   # run.sh → AC3g/AC14u;dense.sh → AC14d
python tools/mesh_gen/s4_seam_regress.py <fr> --ref <ref_fr> --fp-src a,b [--fp-max 600]
python tools/mesh_gen/s4_underlay_leak.py <fr> --part U --order ... --ref <ref_fr> --fp-src a,b
```
json 新欄 `fp`:`valid / reason / a_out / fp_px_max / raw_AC3g|raw_AC14u / raw_new_max|raw_excess_max`。出版時仍把宣告與 island_scan 證據寫進 rig README。
證據:`tools/mesh_gen/s4_data/chunk60/audit_418/`(calib.json、dense raw/fp、ring_opacity_probe.py)。

## chunk 419 (f2b):AC3p / AC3d 接 fp + `b_out` 漏洞修補
- `s4_seam_pocket.py --ref R --fp-src a,b`:valid 時 `core_fp = core ∖ fp ∩ core_REF`(足跡外 α 不變 → 足跡外新 core 只可能來自移除造成的元件合併/S 天然縫縮小)。raw 在 `fp.raw_AC3p`、每幀 `core_raw/core_max_raw`。`s4_dense_gate --fp-src` 同步傳給 cand 的 pocket → AC3d(`fp.raw_AC3d`)。`rig_v71/run.sh` AC3p 行吃 `FP_SRC`(需 REF)。
- **盲區發現**:AC3p 對「單件內部洞」與「貼本體塞子」移除結構性盲(洞落在 S 自身 close9 天然縫 → 被扣),所以 416/417 沒見假回歸;只有**孤島塞子**(S 非最大連通塊卡在他件 close9 縫)移除會讓 AC3p raw 升(合成 N4 Idle fox_ears 37→646 ❌)。
- **漏洞 + 修補(影響所有 fp 閘)**:舊 valid 只看 `a_out`(|Δα|≥64)。足跡外 α 小變化(Δ≤50)但跨 128 → 各閘 128 二值化看得到新縫,卻被歸因吞掉(P11c:1179 翻轉、raw core 652 → fp 37 = REF)。`s4_fp_zone` 新增 **`b_out` = 足跡外 α≥128 二值翻轉數,須 0**;416/417/418 實案 N1/N2/P1 皆 b_out 0(不回歸)。
- 校準(`audit_419/calib.json`,合成器 `synth_island.py` / `synth_plug.py` / `synth_hole.py`):N2/N4–N8 fp 全 valid;P7 宣告錯件、P9n 足跡 638>600、P10 fp-max 300、P11/P11b/P11c 跨 128 小變化 → 全失效退回 ❌。

## chunk 420 (f2c):AC9r / AC9c(洞類)接 fp
- `s4_render_holes.py --ref R --fp-src a,b`:valid 時每幀新孔 `nm ∖ fp`(AC9r_ref / AC9r_any);raw 在 `fp.raw_new_max / raw_AC9r_ref / raw_AC9r_any`。
- `s4_carry_hole.py --ref R --fp-src a,b`:valid 時 `N = Hc∖Hr∩SN ∖ fp`;raw 在 `fp.raw_big_max / raw_AC9c`。
  理由:close 對移除單調(t 變小 → close(t) 不增),b_out=0 保證足跡外 t 不變 → 純移除的新 close 孔 ⊆ fp。AC9r 的 slot 孔 / cover 同理只在 fp 內變。
- `rig_v71/run.sh` 兩行吃 `FP_SRC`(需 REF)。無 `--fp-src` 時與舊版逐位元相同。
- **發現**:419 的孤島塞子移除(N4–N8)對 AC9r/AC9c raw **不構成假回歸**(raw 新孔 ≤2、最大新塊 ≤17 < 80)→ 洞類閘只在「移除件蓋住 tails 孔」或「挖 ≥~9×9 實心塊」時才會報;fp 是保險而非剛需。
- 校準(`audit_420/calib.json`):N9 tails_mass 12×12、N10 skirt 12×12(Idle/Swish)raw ❌ → fp ✅;P12 未宣告額外洞、P13 宣告錯件、P14 fp-max、P15 足跡外 α×0.72 跨 128(a_out 0、只 b_out 13455 抓到)、P16 → 全失效保持 ❌。實案 N2(v70→v71)valid、b_out 0、布林不變。
- 限制同 418:宣告是語意決策;「把真洞宣告成碎屑」閘會放行(N9 本身就是這種形狀),fp_px_max 600 是唯一量上限。
