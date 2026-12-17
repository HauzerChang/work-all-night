#!/bin/bash
# chunk370(同 v32):四動畫全閘一鍵(REF=上一版 final 同動畫幀,需先跑 v22 到 $REFW)。bash all4.sh <tag> <spine-webgl.js> <work> <refwork>
T=$1; RT=$2; W=$3; RW=$4; S=tools/mesh_gen/s4_data/chunk60/rig_v77/run.sh
REF=$RW/final/Idle/fr bash $S $T $RT $W Idle 12 > $W.$T.Idle.log 2>&1 &
REF=$RW/final/Head_Tilt/fr EVAL_ARGS="--face-range 2,14" bash $S $T $RT $W Head_Tilt 24 > $W.$T.Head_Tilt.log 2>&1 &
REF=$RW/final/Arm_Sway/fr EVAL_ARGS="--face-range 0.5,6" bash $S $T $RT $W Arm_Sway 24 > $W.$T.Arm_Sway.log 2>&1 &
REF=$RW/final/Tail_Swish/fr EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" bash $S $T $RT $W Tail_Swish 24 > $W.$T.Tail_Swish.log 2>&1 &
wait
# chunk382 (g):AC5x 擬態蓋件閘(需四動畫曝光聯集,~80 秒)放在 wait 之後;寫到 eval/<tag>/All/ 讓 s4_gate_table 收得到(它只掃 <anim>/*.json)
LY=$(python -c "import json;print(json.load(open('tools/mesh_gen/s4_data/chunk60/rig_v77/cfg_$T.json'))['layers'])"); E=tools/mesh_gen/s4_data/chunk60/rig_v77/eval/$T/All; mkdir -p $E
python tools/mesh_gen/s4_exposure_census.py $LY assets/jiuwei_yanlian_char_crop.png $W/$T --json $E/ac5x.json > $W.$T.ac5x.log 2>&1; python -c "import json;r=json.load(open('$E/ac5x.json'));print('AC5x',r['AC5x'],r['worst'],r['worst_blob'],r['sum_mimic_exp'],r['sum_mimic_exp_w'])"
# chunk383 (h):AC5w 怪補料閘(s4_weird_fill.py ring 模式,auto 門檻 = max(12, 1.5×天然 p99.5);曝光 H 色不在本件環帶可見色域內且不像原圖,最大塊 ≤40)
python tools/mesh_gen/s4_weird_fill.py $LY assets/jiuwei_yanlian_char_crop.png $W/$T --exp-cache $W/$T/expc_ac5w --json $E/ac5w.json > $W.$T.ac5w.log 2>&1; python -c "import json;r=json.load(open('$E/ac5w.json'));print('AC5w',r['AC5w'],r['worst'],r['worst_blob'],r['sum_weird_exp'],r['sum_weird_exp_w'])"
# chunk384 (j):AC5w pad 敏感度帶 —— pad 40 也必須過(strict 錯位移植正對照 pad 32–48 全召回、64 掉;pad 32 真資料假陽性毛束 88px;pad 40 抓到 v45 平塊 64px)
python tools/mesh_gen/s4_weird_fill.py $LY assets/jiuwei_yanlian_char_crop.png $W/$T --exp-cache $W/$T/expc_ac5w --ring-pad 40 --json $E/ac5w_p40.json > $W.$T.ac5w_p40.log 2>&1; python -c "import json;r=json.load(open('$E/ac5w_p40.json'));print('AC5w_p40',r['AC5w'],r['worst'],r['worst_blob'],r['sum_weird_exp'],r['sum_weird_exp_w'])"
# chunk385 (k):AC5p 平塊紋理閘(s4_flat_patch.py:曝光 H 12px tile 高頻能量 / ring 內同色 V 能量 < k(天然 p2,≤0.5);每件 平 tile 率 ≤6% 且最大塊 ≤576px)
python tools/mesh_gen/s4_flat_patch.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --json $E/ac5p.json > $W.$T.ac5p.log 2>&1; python -c "import json;r=json.load(open('$E/ac5p.json'));print('AC5p',r['AC5p'],r['worst'],r['worst_blob'],r['sum_flat'],r['sum_flat_w'])"
# chunk386 (l):AC5b 方塊硬接縫閘(s4_lp_step.py:曝光 H 16px tile 硬直線階梯數 ≥ 天然 V p98 → block tile;每件 rate ≤6% 且最大相連群 ≤3 tile;硬貼方塊召回 0.75–0.91、天然 1.8%)
python tools/mesh_gen/s4_lp_step.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --json $E/ac5b.json > $W.$T.ac5b.log 2>&1; python -c "import json;r=json.load(open('$E/ac5b.json'));print('AC5b',r['AC5b'],r['worst'],r['worst_group'],r['sum_block_tiles'],r['sum_step_exp_w'])"
# chunk387 (n):AC5L 長直軸向軟接縫閘(s4_long_line.py:σ1.5 梯度軸向 ±15° 1px 脊沿邊 ≥32px;曝光 H 線像素 ≤ max(8, 3×同件 V 天然密度×|H|);tails B48 軟貼召回 0.63–0.79、天然 0)
python tools/mesh_gen/s4_long_line.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --json $E/ac5l.json > $W.$T.ac5l.log 2>&1; python -c "import json;r=json.load(open('$E/ac5l.json'));print('AC5L',r['AC5L'],r['worst'],r['worst_line_H'],r['sum_line_H'],r['sum_line_H_w'])"
# chunk388 (o):AC5o 紋理相干崩塌閘(s4_tex_coh.py:結構張量相干 ρ4 tile 12;曝光 H low(< 同件 V p5)比例 ≤0.10 且最大群 ≤ max(4, V 群);合成 mosaic B4–B12 召回 0.78–1.0、天然 0)
python tools/mesh_gen/s4_tex_coh.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --json $E/ac5o.json > $W.$T.ac5o.log 2>&1; python -c "import json;r=json.load(open('$E/ac5o.json'));print('AC5o',r['AC5o'],r['worst'],r['worst_rate'],r['worst_group'],r['sum_low'])"
# chunk389 (p):AC12v 蓋件夾縫帶閘(s4_gap_band.py:C 閉運算 k15 夾住的 P 可見細帶(半寬 ≤6、夾住度 ≥0.55),平衡 kNN 投票像 C ≥0.65 → 每對面積 ≤60;正對照挖帶召回 0.94)
python tools/mesh_gen/s4_gap_band.py $LY $W/$T/Arm_Sway/spine/jiuwei.json --json $E/ac12v.json > $W.$T.ac12v.log 2>&1; python -c "import json;r=json.load(open('$E/ac12v.json'));print('AC12v',r['AC12v'],r['worst'],r['worst_area'],r['sum_like_C'],r['n_like_C'])"
# chunk390 (r):AC5v 紗罩色調閘(s4_veil_tint.py:半透明蓋件下曝光 H tile 群的 L 對比 r_sd(對同件 V 同 L 帶)< 天然空間相鄰群 p5 → veil;合成紗罩 t≥0.2 召回 1.0、t 0.1 0.73–0.78)
python tools/mesh_gen/s4_veil_tint.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --json $E/ac5v.json > $W.$T.ac5v.log 2>&1; python -c "import json;r=json.load(open('$E/ac5v.json'));print('AC5v',r['AC5v'],r['worst'],r['worst_group'],r['worst_margin_sd'])"
# chunk391 (s):AC5v_t8 —— T8 tile、群 ≥5 tile 才判(m3 負結果:3-tile 群把天然平滑皮膚/布邊判 veil),+ c4 L-lift(暗件紗罩把 L 抬出 V p99+3 → 無同 L 帶參照,c3 靜默略過;群內比例 >0.25 → veil)。
#   boot_right 端到端注入 t0.15/0.3:T16 看不到、T8m5 lift 0.54/0.98 抓到(AC5w 也抓到 → 冗餘獨立偵測器)
python tools/mesh_gen/s4_veil_tint.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --tile 8 --min-tiles 5 --json $E/ac5v_t8.json > $W.$T.ac5v_t8.log 2>&1; python -c "import json;r=json.load(open('$E/ac5v_t8.json'));print('AC5v_t8',r['AC5v'],r['worst'],r['worst_group'],r['worst_margin_sd'])"
# chunk392 (t):AC5p_knn —— AC5p 同色參照(ΔLab≤15)<60 的 tile 舊版靜默略過(v52 tails_mass 87/322 tile);knn 退路 = ring 內色距最近 60 個 V 當能量參照(k 仍由同色天然分布定)。
#   色偏掃描(s4_ref_skip_audit):舊 AC5p 召回 δ16→0.92、δ30→0.33、δ60→0;knn 全 δ 1.0(δ60 0.92);天然 FP(knn 參照)≤0.037。'all'(不限色)退路天然 FP 達 0.37 → 負結果。
python tools/mesh_gen/s4_flat_patch.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --fallback knn --json $E/ac5p_knn.json > $W.$T.ac5p_knn.log 2>&1; python -c "import json;r=json.load(open('$E/ac5p_knn.json'));print('AC5p_knn',r['AC5p'],r['worst'],r['worst_blob'],r['sum_flat'],r['sum_noref_tiles'])"
# chunk393 (u):AC5x_ring —— AC5x 高斯參照權重不足(離 V >~50px 深 H,v53 tails_mass 12880 曝光 px)舊版靜默略過,AC5w 又把像原圖(d_cov<12)的交給 AC5x → 深處「異色蓋件拷貝」兩閘皆盲。
#   s4_mimic_depth_audit 機制掃描(層+原圖同換異色):舊召回 tails 深度 0-16 0.94 → 16-32 0.69 → ≥32 全 0;ring 退路(色距最近 ring V)全深度 1.0;天然 FP(V 盤 r40/60 留一,蓋件=本件色最壞)blob>40 1/112、px ≤0.5%。
python tools/mesh_gen/s4_exposure_census.py $LY assets/jiuwei_yanlian_char_crop.png $W/$T --fallback ring --json $E/ac5x_ring.json > $W.$T.ac5x_ring.log 2>&1; python -c "import json;r=json.load(open('$E/ac5x_ring.json'));print('AC5x_ring',r['AC5x'],r['worst'],r['worst_blob'],r['sum_mimic_exp'],r['sum_noref_exp'])"
# chunk394 (w):AC12v_wide —— AC12v colour_test 參照不足(P 帶外 6–24px V <20)舊版靜默丟帶(v53 skirt|tails 110px、hfr|earrings 246px)。
#   s4_gap_band_noref_audit 遮蔽掃描:舊召回 keep∞/12 0.97 → keep6 0.29 → keep0 0.20;wide(tier1 = P V 6–64px)召回 0.94(環隙 24/40);
#   tier2(P alpha 含 H)只報告不判閘(H 由周邊補 → 被 C 污染;端到端 earrings 全換髮色 vote 0.617 抓不到)。
python tools/mesh_gen/s4_gap_band.py $LY $W/$T/Arm_Sway/spine/jiuwei.json --fallback wide --json $E/ac12v_wide.json > $W.$T.ac12v_wide.log 2>&1; python -c "import json;r=json.load(open('$E/ac12v_wide.json'));print('AC12v_wide',r['AC12v'],r['worst'],r['worst_area'],r['n_tier'],r['n_noref_bands'],len(r['t2_report']))"
# chunk395 (x):AC5s_delta —— 小曝光 tile(<60px,v53 6235px)tile 型閘全不判;端到端注入覆蓋矩陣(s4_untiled_inject)rim±10/flat/blur 在 hair/skirt/choker/leg 細條上 0 閘抓到。
#   s4_strip_gate:每個 untiled 連通塊 vs 單側鄰 V 帶的 dL/dab/hf,形狀匹配 null 標準化成 z;絕對判 null 失準(偽塊 FP 2–4%、真塊 ~40% 旗標且目視多天然)→ 只報告;
#   判閘 = 相對 v53 基線(audit_x/ac5s_baseline_v53.json)的回歸:z 增 ≥0.5 且新 z ≥0.75,或 hf 降 ≥0.5。校準 away20 0.94、chroma 0.84、rim±20 0.64–0.71、blur 0.68、flat 0.13(細條紋理無定義);合法 rim±3 ≤0.06、noise 0。
python tools/mesh_gen/s4_strip_gate.py $LY $W/$T --exp-cache $W/$T/expc_ac5w --baseline tools/mesh_gen/s4_data/chunk60/rig_v53/audit_x/ac5s_baseline_v53.json --json $E/ac5s.json > $W.$T.ac5s.log 2>&1; python -c "import json;r=json.load(open('$E/ac5s.json'));print('AC5s',r['AC5s'],r['worst'],r['worst_blob'],r['n_judged'],r['n_flag_abs'],r['sum_noref_px'])"
# chunk424 (i2f):AC5g 同材質烤入結構閘(s4_ac5g_gate.sh = bake_census --opaque 250 四動畫 → s4_orient_ghost;每件 n_ok≥5:rate ≤ max(.10,2×null) ∧ 最大群 ≤3;~80 秒)。
#   校準:v71 ❌(tails 44 + boot_right 3/15)、v73 ❌(tails 27)、v74 ✅(tails 15/159 grp2,boot_right 1/13 margin 0);真渲染注入 band 旋轉 90° 8 塊 3/3 seed ❌、雜訊/原樣 ✅。
bash tools/mesh_gen/s4_ac5g_gate.sh $LY $W/$T $E/ac5g.json > $W.$T.ac5g.log 2>&1; cat $W.$T.ac5g.log | tail -1
# chunk425 (i2b):AC5r 貼 Γ 細線閘(s4_ac5r_gate.sh;用上一行 AC5g 的 bc 遮罩;~2 秒)
bash tools/mesh_gen/s4_ac5r_gate.sh $LY $W/$T $E/ac5r.json > $W.$T.ac5r.log 2>&1; cat $W.$T.ac5r.log | tail -1
# chunk427 (i2d):AC5h 形狀幽靈(s4_ac5h_gate.sh;用 AC5g bc 遮罩;~15 秒)。判 AC5h_pool;逐件只報告。
bash tools/mesh_gen/s4_ac5h_gate.sh $LY $W/$T $E/ac5h.json > $W.$T.ac5h.log 2>&1; cat $W.$T.ac5h.log | tail -1
# chunk401 (e):AC3d/AC14d 密取樣回歸閘(dense.sh:候選 + REF 各 4× 幀 PER_SLOT 渲染,~10 分;REF 密渲染快取在 $RW/final/<anim>/frD*)。無 REF($RW/final 不存在)→ 略過。
#   校準:pc a 關 key 0.48/0.49/0.50 → f23 174px 抓到(between=True,24 幀全過);0.52 → 再加取樣幀 f24;b/c 時窗放寬 → 過(c 1.36 密 Σ 2125→2075)。
#   ac3d.json 另有 hidden_between(只報告):REF 也有的取樣間舊孔(v57:Swish f41 239px (54,337)、HT f53 78、Idle/Arm 43 —— 皆 cluster B 楔 (36–54,325–338) 或 f16–17 天然縫 (113,407))
[ -d $RW/final ] && bash tools/mesh_gen/s4_data/chunk60/rig_v77/dense.sh $T $RT $W $RW
