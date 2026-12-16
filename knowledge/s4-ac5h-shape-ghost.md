# S4 — AC5h 形狀幽靈(H 剪影沿蓋件輪廓)閘 + rig_v76(chunk 427,(i2d))

## 問題
切件時後件被前件蓋住的部分(H)α 是「沿前件輪廓 Γ 切、再外擴固定幾 px」補出來的 → H 內剪影 = Γ 的平移。
動畫中前件擺開、曝光到後件 α 邊時,後件剪影長得像前件舊輪廓(**形狀幽靈**);RGB 類閘(AC5g 方向場、AC5r Γ 細線)都看不到,
`s4-orient-ghost.md` 教訓 2 早就記錄過(boot_right H 剪影沿 boot_left 輪廓)。

## 工具 `tools/mesh_gen/s4_shape_ghost.py`(+ `s4_ac5h_gate.sh`,已進 `rig_v76/all4.sh`)
- sil = α≥128 的 1px 邊,n_α = α 有號距離梯度(σ1.5);Γ = front(bake_census --opaque 250)邊界,n_Γ = front 有號距離梯度(σ2)。
- **內部 Γ**:只取 Γ 外側 2px 內有本件 V(可見 α)的段。Γ 外側是背景 = 角色外輪廓,前後件共用剪影,後件貼它是天然的(r1 誤報主因)。
- E = sil ∩ front ∩ dilate(exposed,1) ∩ d_Γint ≤ 6;par = |n_α·n_Γ| > .95。test = E 中 par 比例(曝光幀數加權)。
- null:本件 V 剪影對「front 平移 dd∈{8,16,24,40} × 12 向」同樣量 → 每平移一個比例;thr = max(.2, p97)。每件 E ≥ 40 且 null ≥ 8 才判。
- **判閘 = AC5h_pool**(可判件 E 加權 test ≤ E 加權 thr);逐件旗標只報告。~15 秒。

## 校準(`chunk60/audit_427/calib_v75.json`,v75 遮罩)
| 案 | 逐件(10 可判件) | 合池 test / thr |
|---|---|---|
| trunc k=1/3/6/9(合成:H α 擴滿再沿 Γ 平移 k 切) | 9/10、8/10、7/10、6/10 旗標 | .90/.57、.91/.58、.84/.58、.74/.58 **全 ❌** |
| perturb amp 3/6 × 3 seed(H 剪影平滑隨機擾動 σ4 = 非 Γ 形狀) | 3/30、0/30 | .31–.41 / .62 **0/6 誤報** |
| v75 實際 | 4 件旗標(hfl/hfr/skirt/leg_left) | .583 / .635 ✅(餘裕 .05) |

## 演進
| 版本 | 改動 | 結果 |
|---|---|---|
| r1 | 全 Γ、tile 比例(T12) | tile null p97 = 1.0(全無鑑別力)→ 改每平移一個比例 |
| r1b | 每平移比例 null | trunc 39/42,但 perturb(σ8)17/72 誤報 |
| r2 | 只算內部 Γ + E 與 null 同選取(d ≤ dmax) | 誤報仍高:σ8 振幅 3px 擾動斜率 ~20°,大半仍 <18°(= 平行)→ **負對照本身設錯** |
| r3 | perturb σ4 | 逐件 3/60 誤報、合池 0/6;minpx 40 |
| dmax 10 | — | 召回 77% 但 perturb 誤報 12.5% → 留 6 |

## 修補 `tools/mesh_gen/s4_shape_ghost_fix.py`(→ rig_v76)
E∩par 附近 8px、front ∩ dilate(α,k) 新增 α=255、RGB = TELEA 本件色(只動 front → setup 合成 0px,`s4_setup_composite_diff.py`)。
- **膨脹不會讓平行邊變不平行**(平行邊外擴 k 還是平行邊):hair_front_l/r、skirt k4/k8 後 test 反升(.53→.67、.65→.78、.59→.63)—
  剩下的 E 在細條前件另一側 Γ 上(擴到底)。只有「新邊被推出曝光範圍」才有效:**leg_left** E 93→45、test .78→.59。
- 真渲染(quick 四動畫重算遮罩):leg_left AC5h .82→.44 ✅;92 幀中 88 幀有差,差異 = leg_left 與暗色 sash 之間一條 **1px 透底亮縫被蓋掉**
  (`audit_427/leg_left_fix_TS_f07_v75_v76_diff.png`);AC5t_r .095/.077/.064/.045 → .098/.080/.065/.046(旗標數同,分母 tile 少 = 腿多蓋 tails);
  AC5g ✅、AC5r ✅、AC5r_small 多 1 tile(leg_left 進池,單件 ≤1 容許)。

## 教訓
1. **負對照要先驗它真的是負的**:σ8 振幅 3px 的「隨機形狀」斜率太小,仍大半平行 → 看起來像偵測器誤報,其實是負對照設錯。
2. 共用外輪廓(Γ 外是背景)≠ 形狀幽靈;判據必須限內部 Γ。
3. 平行邊只能「推出曝光」或「重畫形狀」,膨脹修不了細條遮擋物下的平行邊(hair/skirt 剩餘旗標需要剪影補全 = 用 V 剪影曲率外插,未做)。
