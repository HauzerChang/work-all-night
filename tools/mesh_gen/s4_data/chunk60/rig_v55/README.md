# rig_v55(chunk398)— (a2) tails_mass 擺開自身右緣露底 → 反推隱藏延伸

綁定 / 曲線 = rig_v54;layers = rig_v54 + `18_tails_mass.png` 腿下隱藏延伸 E 1985px(`build.sh` → `s4_tail_extend.py`)。

## 問題
Tail_Swish 尾巴左擺時,原本貼 leg_left 左緣的 tails 右緣跟著離開 → 手|腿之間透明楔(v54 f06–f08 ~350px)。setup 不透明 → 口袋底墊無種子;
tails 圖層在腿下只延伸到 x≈225,擺幅需要更深。

## 做法
四動畫每幀缺口像素(α<128、原圖 L≥13、bbox 170–250×370–570)用 tails K12 近鄰頂點仿射反推回圖層座標(對可見像素驗證色差 median ~1);
只收:圖層透明、距 α ≤50、上層件覆蓋(Idle f00 slots)α≥250;閉運算 5 + grow 2;色 = tails 本件 TELEA。

## 輪次
| 輪 | 內容 | 缺口 max Swish / I / HT / A | 閘 | 結果 |
|---|---|---|---|---|
| r0 | v54 | 359 / 93 / 93 / 86 | 234 ✅ | — |
| r1 | E(bbox y≥440)1854px | 77 / 69 / 69 / 69 | AC9r_ref ❌ ×4(新封閉孔 25–83) | 查因 |
| r2 | E(bbox y≥370)1985px | 77 / 69 / 69 / 69 | AC9r_ref ❌(新孔像素在 v54 合成本來就透明 = 被圍成封閉);AC1m_r ❌ Swish 38 / Arm 3 | 閘語意 |
| r3 | AC9r_ref `--ref-open-ok`(+正對照) | 同 | AC9r ✅ ×4 | — |
| r4 | + `--protect pocket_under`(反推保護集,E 1444) | **148** / 67 / 71 / 69 | AC1m_r 仍 ❌ Arm 3 | 楔重開 → 棄 |
| r5 | r2 + AC1m_r `--ref-excess`(新旗標只計 excess>tol;r2 新塊 excess −21.6 = 位移帶) | 77 / 69 / 69 / 69 | **234 項 0 回歸** | **final** |

## 驗收
- 缺口(bbox 內透明 & 原圖有內容)Σ:Swish 2223→534、Idle 488→386、HT 1007→778、Arm 740→536。剩餘 = 輪廓 1px 縫 + HT f05 非 tails 小塊。
- setup:只 8px 變(197–204,494–503),皆為 v54 setup **透明孔**被填(α 0→1,色距原圖 15–43);因覆蓋取 Idle f00 而非嚴格 setup(工具 `--cover-prefix`)。
- 紋理閘(AC5x/w/p/b/L/o/v/s、ring/knn/wide)全 ✅;AC5p Σ 649→865、AC5x_ring noref 13501→14408(曝光變多,未過門檻)。
- `cmp_v54_v55.png`:上 v54、下 v55;欄 = 原圖、Swish f00/f04/f06/f07/f09/f12(洋紅 = 透明)。`extend_mask.png`:洋紅 = E。

## 重現
`rig_v54/all4.sh final <rt> /tmp/w54 /tmp/none`(事後 `git checkout -- rig_v54/eval`)→ `bash rig_v42/ac1m.sh rig_v54/cfg_final.json /tmp/w54/final <rt>`
→ `bash rig_v55/build.sh /tmp/w54/final` → `rig_v55/all4.sh final <rt> /tmp/w55 /tmp/w54`(`NODE_PATH=$(npm root -g)`)
→ `bash rig_v55/ac1m.sh rig_v55/cfg_final.json /tmp/w55/final <rt> /tmp/w54/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v54/eval/final rig_v55/eval/final`。
