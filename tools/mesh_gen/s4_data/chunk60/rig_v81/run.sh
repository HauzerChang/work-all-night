# 用法: bash tools/mesh_gen/s4_data/chunk60/rig_v15/run.sh <tag> <spine-webgl.js> [work_dir] [anim=Idle] [frames=12]  (chunk352:+AC5h_hr/AC12d hand_right/AC10f)
# 用法: bash tools/mesh_gen/s4_data/chunk60/rig_v12/run.sh <tag> <spine-webgl.js> [work_dir] [anim=Idle] [frames=12]
# build → PER_SLOT render(指定動畫)→ AC1–AC4/AC3s eval → vertex dump → AC3s_c(攜帶天然縫/非關節分離)→ AC6 cloth → AC8 mesh 剪切
# 環境變數:RIGD(cfg 目錄)、EVAL_ARGS(傳給 s4_rig_eval.py,例:--tails-range 29.3,73 --face-range 0.5,4)
# chunk383 (i):REF 指向不存在目錄 → 警告並當作無 REF(舊版 s4_render_holes 等會崩)
if [ -n "$REF" ] && [ ! -d "$REF" ]; then echo "WARN REF=$REF 不存在 → 略過 REF 回歸閘" >&2; unset REF; fi
set -e; T=$1; RT=$2; A=${4:-Idle}; N=${5:-12}; D=${RIGD:-tools/mesh_gen/s4_data/chunk60/rig_v81}; W=${3:-/tmp/s4_rig_v79}/$T/$A
python tools/mesh_gen/s4_rig_build_v2.py --cfg $D/cfg_$T.json --out $W/spine >/dev/null
PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $W/spine $W/fr $RT $N $A >/dev/null
python tools/mesh_gen/s4_rig_eval.py $W/fr $EVAL_ARGS ${GAPREF:---setup-gap-ref 3634} | python -c "import json,sys;r=json.load(sys.stdin);print('AC',r['AC'],'seams_max',max(s[0] for s in r['seams_per_frame']),max(s[1] for s in r['seams_per_frame']),'amp',r['amp_p95'],'loop',r['loop_maxdiff'])"
node tools/mesh_gen/s4_rig_vertex_dump.js $W/spine $W/verts.json $RT sash_train,sleeve_left,hair_main,tails_mass 24 $A >/dev/null
ALL=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/spine/jiuwei.json'))['slots']))")
node tools/mesh_gen/s4_rig_vertex_dump.js $W/spine $W/verts_all.json $RT $ALL $N $A >/dev/null
python tools/mesh_gen/s4_rig_seam_carry.py $W/fr $W/spine $W/verts_all.json
for s in "sash_train y" "sleeve_left x-" "tails_mass radial"; do set -- $s; python tools/mesh_gen/s4_rig_cloth_metric_v2.py $W/verts.json --slot $1 --axis $2 --json $W/fr/ac6v2_$1.json; done; python tools/mesh_gen/s4_rig_cloth_metric_v2.py $W/verts.json --slot hair_main --axis y --spine $W/spine/jiuwei.json --pin-bones chest --json $W/fr/ac6v2_hair_main.json  # chunk370 hair_main 排除 chest 釘住頂點  # chunk345 AC6v2(角度相位、徑向)
python tools/mesh_gen/s4_rig_mesh_distort.py $W/spine/jiuwei.json $W/verts_all.json --slot tails_mass --slot sash_train --slot sleeve_left --slot hair_main --slot rest_sleeve_r --slot rest_head --slot hair_front_right --slot hair_front_left --slot rest_torso --slot earrings --json $W/fr/distort.json
python tools/mesh_gen/s4_rig_motion_metric.py $W/spine/jiuwei.json --anim $A 2>/dev/null | tail -1 || true
mkdir -p $D/eval/$T/$A; cp $W/fr/sheet.png $W/fr/idle.gif $W/fr/report.json $W/fr/distort.json $W/fr/seam_carry.json $W/fr/ac6v2_*.json $D/eval/$T/$A/ 2>/dev/null || true
# chunk344 追加:AC9r 渲染封閉孔 + AC5c 渲染裂線
python tools/mesh_gen/s4_render_holes.py $W/fr ${REF:+--ref $REF --ref-tol 12 --ref-open-ok} ${REF:+${FP_SRC:+--fp-src $FP_SRC}} --json $W/fr/holes.json  # chunk398 --ref-open-ok:REF 同幀已透明的不算新孔(延伸件圍成封閉 = 分類改變);chunk378 --ref:AC9r_any = 絕對 or 每幀新孔 ≤12(補 setup 孔壓低門檻的假 fail)
python tools/mesh_gen/s4_render_crack.py $W/fr | tail -1
cp $W/fr/holes.json $D/eval/$T/$A/ 2>/dev/null || true
python tools/mesh_gen/s4_hcut_step.py $W/fr --json $W/fr/hcut.json | cut -c1-120; cp $W/fr/hcut.json $D/eval/$T/$A/ 2>/dev/null || true   # chunk347 AC11h
python tools/mesh_gen/s4_vcut_slip.py $W/spine $W/verts_all.json --x 330,331 --json $W/fr/vcut.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC11v',r['AC11v'],'max',r['max'],'worst',r['worst'])"; cp $W/fr/vcut.json $D/eval/$T/$A/ 2>/dev/null || true   # chunk348 AC11v
python tools/mesh_gen/s4_cut_census.py $W/fr $W/spine $W/verts_all.json --nat --json $W/fr/census.json --mask-out $W/fr/census.png | cut -c1-200; cp $W/fr/census.json $W/fr/census.png $D/eval/$T/$A/ 2>/dev/null || true   # chunk349 AC11c;chunk362 --nat 天然直輪廓排除(正 12/負 4 對照校準)
python tools/mesh_gen/s4_cut_census.py $W/fr $W/spine $W/verts_all.json --json $W/fr/census_raw.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC11c_raw n_fail',r['n_fail'])"; cp $W/fr/census_raw.json $D/eval/$T/$A/ 2>/dev/null || true   # 舊定義(只報告,對照 v24)
# chunk350 AC5h:手擺開曝光區整區紋理閘(hand_left 下 tails_mass 隱藏補圖;Arm_Sway 才有大曝光)
LY=$(python -c "import json;print(json.load(open('$D/cfg_$T.json'))['layers'])")
python tools/mesh_gen/s4_exposed_hidden.py $LY $W/spine $W/verts_all.json $W/fr --slot tails_mass --out $W/fr/exp.npz >/dev/null
python tools/mesh_gen/s4_zone_gate.py $LY $W/fr/exp.npz --front hand_left --dilate 12 --json $W/fr/ac5h.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC5h',r['AC5h'],'zone',r['zone_px'],'Er',r['Er'],'line',r['line'],'fgn',r['fgn'],'hole',r['hole'])"; cp $W/fr/ac5h.json $D/eval/$T/$A/ 2>/dev/null || true
# chunk355:AC12d 改 co-move 排除(--spine/--verts;與其下層同移的暗不計)
# chunk351 AC12d:前件攜帶暗邊(sleeve_left 外緣暗暈擺開成暗條;門檻 40,負對照 hand_left/sash_train ≤21)
for s in sleeve_left hand_left; do python tools/mesh_gen/s4_dark_carry.py $W/fr --slot $s --spine $W/spine --verts $W/verts_all.json --json $W/fr/ac12d_$s.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC12d',r['slot'],r['AC12d'],'max',r['max'],'mean',r['mean'])"; cp $W/fr/ac12d_$s.json $D/eval/$T/$A/ 2>/dev/null || true; done
# chunk352:右手(hand_right)擺開曝光區(rest_tails_r region)AC5h_hr + 手指縫 AC12d + 漏切殘留 AC10f
REST=$(python -c "import json;print(json.load(open('$D/cfg_$T.json'))['rest_fg'])")
python tools/mesh_gen/s4_exposed_hidden.py $LY $W/spine $W/verts_all.json $W/fr --slot rest_tails_r --setup-slots $W/fr/slots --out $W/fr/exp_rtr.npz >/dev/null
python tools/mesh_gen/s4_rest_part.py $LY $REST $W/fr/slots/setup_rest_tails_r.png $W/Lr
python tools/mesh_gen/s4_zone_gate.py $W/Lr $W/fr/exp_rtr.npz --slot rest_tails_r --front hand_right --dilate 12 --json $W/fr/ac5h_hr.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC5h_hr',r['AC5h'],'zone',r['zone_px'],'Er',r['Er'],'line',r['line'],'fgn',r['fgn'],'hole',r['hole'])"; cp $W/fr/ac5h_hr.json $D/eval/$T/$A/
python tools/mesh_gen/s4_dark_carry.py $W/fr --slot hand_right --spine $W/spine --verts $W/verts_all.json --json $W/fr/ac12d_hand_right.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC12d',r['slot'],r['AC12d'],'max',r['max'],'mean',r['mean'])"; cp $W/fr/ac12d_hand_right.json $D/eval/$T/$A/
python tools/mesh_gen/s4_leftover_count.py $W/fr --front hand_right --mask tools/mesh_gen/s4_data/chunk60/rig_v15/claim_hand_right.png --src assets/jiuwei_yanlian_char_crop.png --json $W/fr/ac10f.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC10f',r['AC10f'],'max',r['max'],'chance',r['chance'])"; cp $W/fr/ac10f.json $D/eval/$T/$A/
# chunk356 AC13f:切邊暗線(非 PMA 渲染 vs PMA 真值;cfg alpha_bleed 擴色 atlas α=0 texel)
PMA=1 node tools/mesh_gen/s4_rig_render.js $W/spine $W/pma $RT $N $A >/dev/null
python tools/mesh_gen/s4_edge_fringe.py $W/fr $W/pma --json $W/fr/ac13f.json --mask-out $W/fr/ac13f.png | python -c "import json,sys;r=json.load(sys.stdin);print('AC13f',r['AC13f'],'max',r['max'],'mean',r['mean'],'setup',r['setup'])"; cp $W/fr/ac13f.json $W/fr/ac13f.png $D/eval/$T/$A/
# chunk420 (f2c):AC9r(上方 s4_render_holes)/AC9c 也吃 FP_SRC(需 REF;足跡內新孔不計,raw 在 fp.raw_AC9r_any / fp.raw_AC9c)
# chunk358 AC9c:攜帶缺口回歸閘(候選合成 close15 透底孔 − 參考 rig,且屬某件自身凹口;最大新塊 ≤80)。REF=<參考 fr_dir>(同動畫同幀數);未給則只出 per-slot 絕對報告
if [ -n "$REF" ]; then python tools/mesh_gen/s4_carry_hole.py $W/fr --ref $REF ${FP_SRC:+--fp-src $FP_SRC} --json $W/fr/ac9c.json --png $W/fr/ac9c.png; else python tools/mesh_gen/s4_carry_hole.py $W/fr --json $W/fr/ac9c.json; fi; cp $W/fr/ac9c.json $D/eval/$T/$A/
# chunk364:anchor2 錨鄰居稽核(stale 錨;正對照 v25 rest_torso→head + 合成 2 例皆 STALE、負對照 v27 0)
python tools/mesh_gen/s4_anchor_audit.py $D/cfg_$T.json $W/spine $W/fr --json $W/fr/anchor_audit.json | tail -1; cp $W/fr/anchor_audit.json $D/eval/$T/$A/
# chunk367 AC12n:頸肩被帶出的隱藏暗(s4_neck_dark.py;正對照 v29 HT f21 hfl 肩上暗楔 12、門檻 4)
python tools/mesh_gen/s4_neck_dark.py $W/fr --spine $W/spine --verts $W/verts_all.json --json $W/fr/ac12n.json | cut -c1-300; cp $W/fr/ac12n.json $D/eval/$T/$A/
# chunk368 AC12s:袖面碎斑(sleeve_left setup 被蓋針孔 + hair_main 小碎塊浮臂上;s4_arm_speck.py,setup 針孔基線)
python tools/mesh_gen/s4_arm_speck.py $W/fr --spine $W/spine --layers $LY --json $W/fr/ac12s.json --png $W/fr/ac12s.png; cp $W/fr/ac12s.json $D/eval/$T/$A/
# chunk368 AC11r:AC11c Σslip 回歸(對 REF 同動畫 census.json;防 minlen 計數掩蓋)
if [ -n "$REF" ] && [ -f $REF/census.json ]; then python tools/mesh_gen/s4_slip_regress.py $W/fr/census.json $REF/census.json --json $W/fr/ac11r.json | cut -c1-300; cp $W/fr/ac11r.json $D/eval/$T/$A/; fi
# chunk369 AC12g:異件碎塊全件普查(s4_foreign_island.py --dry;O 的 <60px 小島坐在下層 S 足跡上且色近 S → 切錯件,一動就浮)。門檻 ≤4px(單像素殘留)(chunk370 去 --skip hair_main,見 rig_v33 README);rest_* 下層件只報告
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_foreign_island.py --layers $LY --out /dev/null --setup-slots $W/fr/slots --order $ORD --dry --gate-key AC12g --report $W/fr/ac12g.json | head -1 | python -c "import json,sys;r=json.load(sys.stdin);print(json.dumps({'AC12g':r['moved_px']<=4,**r}))"; cp $W/fr/ac12g.json $D/eval/$T/$A/
# chunk372 AC3p:AC3s 扣「setup 背景口袋變寬」元件(s4_seam_pocket.py;合成正對照 128 例旗標 84%/像素 97.7%,盲區=開進既有口袋 ≤100px 的縫)
# chunk419 (f2b):FP_SRC + REF → AC3p 也做足跡歸因(core ∖ fp ∩ core_REF;fp_zone 驗 a_out/b_out;raw 在 fp.raw_AC3p)
python tools/mesh_gen/s4_seam_pocket.py $W/fr ${REF:+${FP_SRC:+--ref $REF --fp-src $FP_SRC}} --json $W/fr/ac3p.json --png $W/fr/ac3p.png; cp $W/fr/ac3p.json $D/eval/$T/$A/
# chunk372 AC14u 全底墊(*_under*、*_back):底墊露在其他件 close15 外 = 外漏;REF 有則逐幀超量 ≤20
for U in $(python -c "import json;print(' '.join(u['name'] for u in json.load(open('$D/cfg_$T.json')).get('underlay',[])))"); do
  python tools/mesh_gen/s4_underlay_leak.py $W/fr --part $U --order $ORD --interior-ok ${REF:+--ref $REF} ${REF:+${FP_SRC:+--fp-src $FP_SRC}} --json $W/fr/ac14u_$U.json | cut -c1-200; cp $W/fr/ac14u_$U.json $D/eval/$T/$A/; done
# chunk373 AC12g_r:rest_* 下層碎塊也算(--rest-in = cfg rest_fg,--dry);門檻 ≤4px
RFG=$(python -c "import json;print(json.load(open('$D/cfg_$T.json'))['rest_fg'])")
python tools/mesh_gen/s4_foreign_island.py --layers $LY --out /dev/null --setup-slots $W/fr/slots --order $ORD --dry --rest-in $RFG --gate-key AC12g_r --report $W/fr/ac12g_r.json | head -1 | python -c "import json,sys;r=json.load(sys.stdin);print(json.dumps({'AC12g_r':r['moved_px']<=4,**r}))"; cp $W/fr/ac12g_r.json $D/eval/$T/$A/
# chunk375 AC5g:袖擺開曝光區(tails_mass 隱藏補圖 ∩ sleeve_left setup 足跡)異色/碎點 16px tile 閘(s4_ghost_gate.py;exp.npz 為 draw-order 修正版曝光)+ 渲染碎點計數(只報告)
python tools/mesh_gen/s4_ghost_gate.py $LY $W/fr/exp.npz --front sleeve_left --json $W/fr/ac5g.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC5g',r['AC5g'],'rate',r['rate'],'gate',r['gate'],'zone',r['zone_px'],'flag',r['flagged'],'/',r['tiles'])"; cp $W/fr/ac5g.json $D/eval/$T/$A/
python tools/mesh_gen/s4_render_speck.py $W/fr --spine $W/spine --zone tools/mesh_gen/s4_data/chunk60/rig_v37/zone_scr_sleeve.png --json $W/fr/rspeck.json | cut -c1-200; cp $W/fr/rspeck.json $D/eval/$T/$A/
# chunk376 AC5t(修正版曝光,calib)+ AC5f/AC5cv 渲染可見異色/細暗線(s4_render_foreign.py;excess 對 f00,只報告)
python tools/mesh_gen/s4_texture_gate.py $LY $W/fr/exp.npz --calib --key legacy_pass --json $W/fr/ac5t.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC5t(legacy,只報告)',r['legacy_pass'],'rate',r['rate'],'gate',r['gate'],'flag',r['flagged'],'/',r['tiles'],'calib_ok',r['calib_ok'])"; cp $W/fr/ac5t.json $D/eval/$T/$A/
# chunk406 (h):舊 AC5t 改只報告(key legacy_pass;layer 自身可見區 213 tile p98 參照,一個 6px 淡點就移 Er_hi 0.035)→ 判閘改 AC5t_r。
# chunk406 (h):AC5t_r 穩健參照 —— neg 改用原圖同件可見區(--ref-src,門檻不受 layer 可見區補料/提亮污染)+ tile 格點 16 偏移(--shift 4,neg 213→3506 樣本)。
#   舊 AC5t:p98 ≈ 第 5 大 tile,(102,414) 6px 淡點寫回 → Er_hi 1.823→1.788;新:Δ0(原圖參照)/ layer 參照 +shift 也只 Δ0.005。
#   校準:TELEA 0.536 / crack 0.937 > gate 0.118 > neg 0.013;chunk405 r3 遮擋暗線寫回(145px)正對照 Idle 0.162/HT 0.135 ❌ 抓到(Arm 0.110 漏,舊 AC5t 抓到 → 兩者並存)。
python tools/mesh_gen/s4_texture_gate.py $LY $W/fr/exp.npz --ref-src assets/jiuwei_yanlian_char_crop.png --shift 4 --key AC5t_r --calib --json $W/fr/ac5t_r.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC5t_r',r['AC5t_r'],'rate',r['rate'],'gate',r['gate'],'calib_ok',r['calib_ok'])"; cp $W/fr/ac5t_r.json $D/eval/$T/$A/
python tools/mesh_gen/s4_render_foreign.py $W/fr --spine $W/spine --json $W/fr/ac5f.json | python -c "import json,sys;r=json.load(sys.stdin);print('AC5f excess_max',r['excess_max'],r['worst'],'AC5cv',r['crack_f00'],r['crack_excess_max'],r['crack_sum_excess'])"; cp $W/fr/ac5f.json $D/eval/$T/$A/
# chunk418 (f2):FP_SRC=件1,件2(宣告移除碎屑件)→ AC3g/AC14u 足跡排除(s4_fp_zone 驗歸因,失效退回原判;raw 在 json fp.*);空 = 舊行為
# chunk378 AC3g:每幀透明縫回歸(close9 縫 ∩ 不在 REF 同幀縫 1px 內;每幀 ≤12;校準:合成裂縫 ≥13px 抓到、v39 vs v38 改善版 8 不抓)+ AC1g setup close5 縫 ≤300
python tools/mesh_gen/s4_seam_regress.py $W/fr ${REF:+--ref $REF} ${REF:+${FP_SRC:+--fp-src $FP_SRC}} --json $W/fr/ac3g.json ${REF:+--png $W/fr/ac3g.png} | cut -c1-300; cp $W/fr/ac3g.json $D/eval/$T/$A/
# chunk379 AC1b:setup 局部錯色塊(s4_setup_blob.py;wrong_top = 上層隱藏補料蓋住下層可見內容 ≤0;校準:v40 4 塊抓到(領結/手環×2/靴口)、合成貼塊 30/30、v41 0)
python tools/mesh_gen/s4_setup_blob.py $W/fr --json $W/fr/ac1b.json --png $W/fr/ac1b.png | cut -c1-300; cp $W/fr/ac1b.json $D/eval/$T/$A/
python tools/mesh_gen/s4_setup_blob.py $W/fr --thr 30 --min-area 20 --json $W/fr/ac1b30.json | cut -c1-200; cp $W/fr/ac1b30.json $D/eval/$T/$A/
# chunk406 (h):AC1f 門檻 6→3(= 無 ≥4px 塊;tails (102,414) 淡點已寫回)。
# chunk405 (c2):AC1bo = thr25/min12 AC1b 塊經來源分類(s4_blob_origin:self_edit 件自身像素被改 vs 切邊混色/取樣天然)後 fill 塊 = 0;
#   AC1f = 無 median 全 setup self_edit 掃描(thr30;距本件被蓋區 ≤2px 的遮擋輪廓暗線刻意提亮不判 —— r3 寫回 → AC5t crack 6→14)最大連通塊 ≤6px(r5:tails (102,414) 6px 淡點寫回會把 AC5t neg p98 參照 tile 拉低 → Er_hi 1.823→1.788、Idle 0.141 卡線 → 暫留,待 AC5t 參照改穩健後收到 0)(median 3 吃掉細斜線:v60 tails (178,452) 23px d70 AC1b 全尺度漏)。校準:注入 12/12 fill、head 切邊 2 塊 natural。
python tools/mesh_gen/s4_setup_blob.py $W/fr --thr 25 --min-area 12 --json $W/fr/ac1b25.json >/dev/null
python tools/mesh_gen/s4_blob_origin.py $LY $W/fr $W/fr/ac1b25.json --json $W/fr/ac1bo.json | tail -1; cp $W/fr/ac1bo.json $D/eval/$T/$A/
python tools/mesh_gen/s4_blob_origin.py $LY $W/fr x --scan --thr 30 --min-area 4 --occl-px 2 --gate-px 3 --json $W/fr/ac1f.json | cut -c1-200; cp $W/fr/ac1f.json $D/eval/$T/$A/
