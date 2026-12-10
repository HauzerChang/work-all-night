# rig_v52(chunk390)— (r) AC5v 紗罩色調閘 + 紗袖下 tails H 對比回復

綁定 / cfg 參數 = rig_v51;只換 layers(`build.sh` 一段:veil_restore → long_line 線遮罩 → seam_soften → hidden_merge)。

## 查因(r)
STATE (r) 假設「紗袖下 tails H 帶紗色調(b* 偏移)」。量化(L 帶匹配,T16 tile 對同件 V 同 L±8 參照):
- 色相/色度:Δb −2、Δch −1.6,都在天然 V 相鄰群分布內(色度隨 L 帶變化大,無鑑別力)→ **不是色調問題**。
- 對比:群 r_sd(局部 5×5 L 標準差中位 / 同 L 帶 V 中位)= **0.888**,天然空間相鄰群 p5 = 0.875 → 貼門檻(≈天然 p6),是輕度「蒙紗」對比壓縮。

## AC5v:`s4_veil_tint.py`
每件把曝光 H tile 分「sheer(紗袖蓋住)/other」兩群,群 median r_sd < 天然 V 空間相鄰同數量群 p5 → veil。
校準 `ac5v_v51_calib.json`(tails_mass):合成紗罩 lab·(1−t)+g·t(g=L88 a2 b−6)召回 t0.1 0.73–0.78、t≥0.2 **1.0**;天然相鄰群 FP 0.025–0.05。
c1 隨機抽樣 null(忽略空間相關,天然相鄰群 FP 0.25–0.35)與 c2 加色度 AND(召回 0.08–0.4 非單調)皆棄。

| 版本 | AC5v | tails sheer r_sd | p5 | margin |
|---|---|---|---|---|
| v51 | ✅(貼線) | 0.888 | 0.875 | 0.013 |
| **v52** | ✅ | 0.999 | 0.875 | **0.115** |

## 輪次
| 輪 | 內容 | 指標 | 結果 |
|---|---|---|---|
| r1 | AC5v 評估器 c1→c3 校準 | c3:召回 t≥0.2 1.0、FP ≤0.05;v51 margin 0.013 | 評估器定版 |
| r2 | `s4_veil_restore`(只 L 高頻 ×k,σ2、feather 6、k 二分 → 1.224)| r_sd 0.887→0.999;全閘 **AC5L ❌**(tails 25px:y≈438 潛伏橫向 patch 接縫被放大,`ac5l_latent_seam_r2.png`)| 回歸 → 修 |
| r3 | + `s4_long_line` 線遮罩 → `s4_seam_soften` poisson grow 6 cut 3 → `s4_hidden_merge` α≥250 | AC5L 0;all4 + AC1m:**225 項 0 回歸**(+AC5v ✅)| **final** |

setup ×4:5px Δ=1(半透明蓋件 α 217–235 邊緣的 feather 像素),其餘逐位元同。動作幀差 >8 最多 61px(Arm_Sway f19,接縫柔化處;`cmp_v51_v52.png` 左 v51 中 v52 右差)。
誠實註記:對比回復的 16k px 大多在四支動畫中仍被紗袖蓋住(袖擺幅小),目前畫面影響小;主要價值是 AC5v 閘本身與未來大幅手臂動作。

## 重現
`rig_v51/all4.sh final <rt> /tmp/w51 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v51/eval`)→ `cp -r /tmp/w51 /tmp/w51ref`
→ `bash rig_v52/build.sh /tmp/w51ref/final /tmp/b52` → `rig_v52/all4.sh final <rt> /tmp/w52 /tmp/w51ref`(`NODE_PATH=$(npm root -g)`;~5 分)
→ AC1m:`bash rig_v42/ac1m.sh rig_v51/cfg_final.json /tmp/w51ref/final <rt>`;`bash rig_v42/ac1m.sh rig_v52/cfg_final.json /tmp/w52/final <rt> /tmp/w51ref/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v51/eval/final rig_v52/eval/final`。
