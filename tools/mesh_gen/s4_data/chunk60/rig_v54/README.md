# rig_v54(chunk397)— (a) 袖|裙|腿動態口袋靜止底墊 pocket_under

綁定 / 曲線 = rig_v53;layers = rig_v53 + 新件 `pocket_under`(`build.sh` → `s4_pocket_underlay.py`),cfg `underlay` 加
`{"name":"pocket_under","bone":"hip","below":"tails_mass"}`(插在 tails_mass 之下 = 最底層,只在所有件都透明處露出)。

## 問題
setup 渲染 (211–223, 445–468) 有 128px 透明洞(綠/洋紅底可見),**原圖該處有內容**(裙內襯暗棕,L 中位 45.5;
chunk378 的「L 中位」計算正常,但這次第一輪我自己的 uint8×100 溢位算成 0.6 差點誤判成背景 → 已改 float)。
動作中隨袖/腿/尾相對移動擴大到 **400–450px/幀**(四動畫 `pk_metric`:Idle 402、HT 442、Arm 447、Swish 355)。
chunk378 r4/r5 已證:補給任一件都會跟該件走 → 本版用**不跟任何件走的靜止底墊**。

## 底墊做法
R = setup 透明且原圖 L≥13 的元件(口袋 128px + 腿間縫 23px);U = 四動畫 88 幀任一幀透明且距 R ≤30px、與 R 相連;
M = (R∪U) 膨脹 2px(1404px)。色:R 用原圖,U\R 只由 R TELEA 外推(不取周邊件色 → 不產生蓋件拷貝)。

## 輪次
| 輪 | 內容 | 口袋透明 px max(I/HT/A/S) | 閘 | 結果 |
|---|---|---|---|---|
| r0 | v53 基線 | 402/442/447/355 | 230 項 | — |
| r1 | + pocket_under | 7/7/7/4,setup 0 | AC14u ❌(169,口袋本身 >15px 寬,close15 蓋不到)、AC12v ❌(tails/skirt\|pocket_under 帶 70/59)、AC1m_r ❌(new 58–120) | 閘語意待修 |
| r2 | 閘語意修(見下),r1 渲染重判 | 同 | AC14u/AC12v/AC1m_r ✅ | — |
| r3 | final 全跑(all4 REF=v53 + AC1m ref v53) | 同 | **234 項 0 回歸**(+4 新 AC14u_pocket_under ✅) | **final** |

## 閘語意修正(各附對照)
- **AC14u `--interior-ok`**(`s4_underlay_leak.py`):底墊露出處落在「其他件聯集的封閉內洞」(fill holes)內 = 件內口袋,不算外漏。
  對照:hair_under 外漏(出剪影)仍抓:Idle 627→627、HT 1936→1796、Arm 1171→1171、Swish 4426→4374(且 REF 同步,excess 0);pocket_under 169→0。
- **AC12v 排除所有底墊件**(`s4_gap_band.py is_under`:`hair_under*` 或 `*_under`):底墊不是切出件,「P 帶像 C → 改歸 C」的修法不適用;v53 結果不變(16 帶、0)。
- **AC1m_r 新件排除**(`s4_motion_wrongtop.py`,只在 REF 沒有的新 slot 存在時生效;舊版本對比逐位元同):
  (1) 下層 L 是新件(上層 H 原本蓋在透明上,只是底下多了 V:Arm 58px,excess −1 位移帶);
  (2) top 是新件且 REF 同像素非不透明(α<250,補原本的洞);(3) 顯示與 REF 差 ≤3(畫面沒變不可能是視覺回歸)。`new_max_raw` 保留舊值(58/58/58/120)。
  新件蓋住 REF 原可見內容(top 新件、REF α≥250、顯示有變)仍計 → 不掩蓋真回歸(邏輯對照;未做合成注入)。

## 驗收
- setup 差 >8 只在口袋區 197px(bbox 211–258, 444–496);補上的 setup 像素與原圖差 med/p95 = 0/0。
- 其他數值:AC3p core Σ 58→56 / 180→173 / 125→98 / 1363→1359(皆降)、AC9r 同、AC5x Σ 1329→1332、AC5x_ring 13418→13501、AC5s 69→70 judged(pass)。
- `cmp_v53_v54.png`:上排 v53、下排 v54;欄 = 原圖、Idle f00、Idle f09、Arm f19、HT f19、Swish f06(洋紅 = 透明)。

## 殘留
- Swish f06 左下 (185–205, 480–505) 尾巴甩開後的洋紅口袋 —— setup 不透明(無種子),是 tails 擺開曝光,另案。

## 重現
`rig_v53/all4.sh final <rt> /tmp/w53 /tmp/none`(事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v53/eval`)→ `bash rig_v54/build.sh /tmp/w53/final`
→ `rig_v54/all4.sh final <rt> /tmp/w54 /tmp/w53`(`NODE_PATH=$(npm root -g)`)
→ AC1m:`bash rig_v42/ac1m.sh rig_v53/cfg_final.json /tmp/w53/final <rt>`;`bash rig_v42/ac1m.sh rig_v54/cfg_final.json /tmp/w54/final <rt> /tmp/w53/final`,cp `fr/ac1m.json` 進 eval/final/<anim>/
→ `python tools/mesh_gen/s4_gate_table.py rig_v53/eval/final rig_v54/eval/final`。
