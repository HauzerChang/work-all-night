# S4 — 擺動件甩開「自身邊緣露底」:反推隱藏延伸(chunk398,rig_v55)

## 問題
Tail_Swish 中 tails_mass 左擺 20–40px(繞 (212,802) 附近 pivot,y≈480 處半徑 ~320px,rot 2.5–6.5°),
原本貼著 leg_left 左緣的尾巴**右緣**跟著離開 → 手與腿之間、腿左緣露出透明楔(v54 每幀 bbox 內透明 & 原圖有內容 max **359px**)。
setup 該處不透明(tails_mass 自己蓋著)→ chunk397 的口袋底墊找不到種子;靜止底墊也不對(尾巴在動,底墊不跟 → 幽靈)。
根因:tails_mass 圖層在腿下的隱藏延伸只到 x≈225,擺幅需要更深。

## 做法:反推(`tools/mesh_gen/s4_tail_extend.py`)
- 每動畫每幀的缺口像素 q(渲染 α<128、原圖 L≥13、bbox 內)→ 用該件 K=12 近鄰頂點(frame 世界座標 `img = (wx+230, 898−wy)` ↔ uv×圖層尺寸)
  最小平方仿射把 q 反推回圖層座標 p。**驗證**:對可見 tails 像素做同樣反推,圖層色 vs 渲染色差 median 0.7–1.3、p90 ≤5.3(映射正確)。
- 收 p 的條件:圖層透明、距現有 α ≤50px、**setup 時被上層件(draw order 在本件之上)α≥250 蓋住** → setup 逐像素不變的構造保證。
- 閉運算 5 + grow 2(仍限 setup 被蓋);色 = 本件既有像素 TELEA(不取別件色)。網格 mesh 會自動長出新 cell(builder 依 α 取 cell),
  徑向權重(s = 離尾根中心距離)讓延伸跟原邊緣同帶運動。

## 結果
| 版 | Swish 缺口 max/Σ | Idle/HT/Arm max | 備註 |
|---|---|---|---|
| v54 | 359 / 2223 | 93 / 93 / 86 | — |
| r1 bbox y≥440 | 77 / 534 | 69 / 69 / 69 | AC9r_ref ❌(見下) |
| **r2 bbox y≥370(final)** | **77 / 534** | 69 / 69 / 69 | E 1985px |
| r4 + `--protect pocket_under` | 148 / 1097 | 67 / 71 / 69 | 楔重開,AC1m_r 仍 ❌ Arm 3 → 棄 |
剩餘 77px 主要是 sash/腿輪廓 1px 縫線(setup 就有)與 HT f05 小塊(非 tails,v54 也有)。

## 閘語意(兩項,皆附對照)
1. **AC9r_ref `--ref-open-ok`**(`s4_render_holes.py`):延伸件把「原本開放到畫面外的透明區」圍成封閉孔 → 舊版算新孔(Idle/HT/Arm 62–80、Swish 26)。
   這些像素在 REF 合成幀**本來就透明**(逐點查:77/77、80/80、24/24、18/18)= 分類改變不是畫面回歸 → 不計;`new_max_raw` 保留。
   正對照:在 REF 不透明處挖 tails 孔 3×3/4×4/6×6 各 8 例 → 召回 0(9px<tol 12,設計內)/ **1.0 / 1.0**。v54 對自己 new 0。
   (被圍住的 (219–237,385–415) 原圖 L≈13 = chunk378「暗口袋不補」那類,不硬補。)
2. **AC1m_r `--ref-excess`**(`s4_motion_wrongtop.py`;`rig_v55/ac1m.sh`):新增旗標只在其所屬旗標塊為 wrong-top(excess = thick − rel > tol)時計 ——
   與 AC1m 絕對閘同判準。r2 的新旗標 = tails 延伸在 Swish f12 滑過 pocket_under 襯裡(thick 7.4 / rel 29 → excess −21.6 = 位移帶)。
   管線對照:`--tol -100`(全部算 wrong-top)時 new_max = raw = 38。未做合成「厚塊 wrong-top」注入(碼 org 通道難偽造,誠實註記)。

## 教訓
- **同一延伸像素在不同幀扮演不同角色**(f06 補缺口、f12 滑過襯裡)—— 「禁止蓋 X」與「補缺口」直接衝突;r4 證明保護集會把硬缺口重新打開。
  優先級:透明破洞(硬缺陷)> 位移帶滑過(AC1m 本身就判為物理合理)。
- 補「擺動件自身邊緣露底」用**反推**比用固定距離膨脹精準:E 只長在真的會被甩出來的地方(Swish 貢獻 792 px、Idle 83、HT 73、Arm 2)。
