# S4 — AC5g 方向場異常閘正式進 all4(chunk 424,(i2f))

## 做了什麼
- 新 `tools/mesh_gen/s4_ac5g_gate.sh <layers> <W/T> <out.json>`:`s4_bake_census --opaque 250`(四動畫曝光聯集)→ `s4_orient_ghost`(全 z>0 件,aerode 3、距離匹配 null)。~70 秒。
- `rig_v74/all4.sh` 在 dense 前加一行 → `eval/<tag>/All/ac5g.json`(頂層 `AC5g` bool → `s4_gate_table` 自動收)。
- `s4_orient_ghost.py` 修正:`worst` 只在可判件(n_ok ≥5)中挑(舊版挑到 leg_right n_ok=1 rate 1.0,誤導);新增 `worst_lim/worst_group/min_margin_tiles/n_judged`、每件 `judged/margin_tiles`;
  診斷用 `--dump`(每個曝光 H tile 的判定狀態 lowcoh/noref/lowR/ok)、實驗用 `--far-sigma`(預設 0 = 關)。預設輸出旗標逐值同 423(15/27/44 重現)。

## 可判範圍
目前只有 **tails_mass(n_ok 159/249)與 boot_right(13/22)** 被判;leg_right n_ok 1(不判),其他件曝光 H tile 不足(minpx 60)。
v74 餘裕:tails 15 vs 上限 16 tile(**1 tile**)、boot_right 1 vs 1(**0 tile**)→ 這兩件任何方向退步都會立刻紅燈(預期行為)。

## 校準(`chunk60/audit_424/calib_inject.txt`;真渲染曝光 mask、注入在真實 front∧exposed H 內)
| 案 | 閘判定 | 塊召回(每塊 ≥1 新旗標) |
|---|---|---|
| 歷史版 v71(真渲染) | ❌ tails 44/169 grp10、boot_right 3/15 | — |
| 歷史版 v73(真渲染) | ❌ tails 27/161 grp5 | — |
| v74 final | ✅ tails 15/159 grp2、boot 1/13 | — |
| tails band8 旋轉 90° ×8 塊(3 seed) | ❌ 3/3 | 0.75 / 0.60 / 0.38 |
| tails band8 45° / 30° | ❌ 3/3 / ❌ 3/3 | 0.25–0.62 / 0.12–0.50 |
| tails 雜訊 σ3 / σ6、原樣 | ✅ 9/9(0 誤報) | ≤0.1(各 1 塊) |
| boot_right band8 90° ×2 塊 | ❌ 3/3 | 0.5 |
| boot_right 45° / 30° | ✅(漏) | 0 —— boot thr 47.7°,45° 以下本來就看不到 |
| boot_right 雜訊 / 原樣 | ✅ 9/9 | 0 |
注意:tails 閘級 100% 召回部分來自 v74 只剩 1 tile 餘裕;**塊級召回才是偵測力**(90° ~0.6)。

## 漏報診斷(`--dump` + `audit_424/missdiag.py`)
注入塊內 tile:**可判(ok+flag)時旗標率 ~0.7**(14/21、9/13、8/10);漏掉的塊幾乎都是**不可判**:
lowcoh(tile 本身無主方向 → 旋轉看不出來,定義上的盲區)、noref(離 V >~90px,σ24 期望場無權重)、lowR(期望場本身多向)。

## 負結果:寬 σ 第二層 ref(`--far-sigma`)
noref tile 改用 σ36/48/64 期望場(null 排除 d<60)→ 只多判 1–5 個 tile,**塊召回 0 增益**(0.75/0.6/0.38 不變),
卻在 v74 多出 2–4 個真值未知的深 H 旗標(σ36/48 使 v74 ❌)。→ 預設關,不進閘。深處外插方向沒有可信參照,與 AC5x_ring 不同(色可外插、方向不行)。

## 下一步候選
- 塊召回上限受 lowcoh/noref 限制:若要再提升,需要「非 V 的方向參照」(例:同件別處相同毛束的方向模板 / 骨架方向先驗),不是放寬 σ。
- boot 類仍靠 (i2b) Γ 平行脊線偵測補(方向閘對 ≤45° 錯向與皮革內部盲)。
