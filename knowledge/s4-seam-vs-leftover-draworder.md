# S4 (p2) ≥4px 可見孔:合法縫 vs 切割殘孔判定 + census 畫序錯誤(chunk 433,rig_v81)

> 承 `s4-pinhole-visible-census.md`(chunk432 只收 ≤3px)。STATE (p2):hand_left 7/9px、sleeve 10px 等 ≥4px 孔逐一判「合法縫 vs 殘孔」。

## 判定器 `audit_433/seam_judge.py`
特徵全對**原圖**(不看補料):
- `dF` = ΔE(原圖孔內均色, 前件 F 3px 環原圖色) —— 小 → 孔內是 F 的材質(殘孔)
- `dB` = ΔE(原圖孔內均色, 透出件 B 在 F 外 24px 內、setup 頂層就是 B 的原圖色) —— 小 → 孔內是 B 的材質(合法縫)
- `line` = 孔 1px 環中原圖 L*<35 比例;`dCO` = setup 合成 vs 原圖 ΔE(setup 忠實度)
- 規則:`dF+4<dB ∧ line<.5` → leftover;`dB+4<dF` → seam;其餘 ambiguous(保守 = 不收)。

**校準**(`audit_433/calib.py`,rig_v80 8 件 setup 頂層內部打 20 個 2–3px 方假孔):
- 正對照(原圖不動 = 殘孔):leftover 10 / ambiguous 10 / **seam 0**
- 負對照(合成原圖,孔內換 B 鄰近色 = 縫):seam 19 / ambiguous 1 / **leftover 0**
→ 0 交叉誤判;召回保守(殘孔一半判 ambiguous),適合「只收有把握的」。

## 🔴 census 畫序錯誤(影響 chunk432 普查與 `s4_pinhole_reown`)
- `s4_crack_reown_fix.order()` 依 `−z` 排序,**z=0 的底墊件(hair_under、hair_under3a–n、hair_under2、pocket_under)被當成最前**;
  但 Spine 真實 slot 順序它們在**最後面**(slot 0–3,在 tails_mass 之後還要後)。
- 後果:(1) chunk432 把 hair_under/hair_under2/pocket_under 的孔(9px)當 setup 可見、填入「畫到該件為止」= 幾乎全身合成色 → 底墊件被塗上前件色(v81 還原成 v79);
  (2) 其他件在底墊件下的孔被誤判成「被更前件蓋住」→ 漏報(真畫序重查多出 sleeve 4 孔、leg_left (248,494)、**hair_main (179,350) = 真的合法縫**)。
- 另一限制:manifest 不含 `rest_*` 殘餘層(rest_torso/rest_head/rest_sleeve_r/rest_tails_r,由 rig builder 產生),近似合成在胸口等處是透明的 —— 這類「部件合成 vs 原圖」量測只在部件覆蓋處有意義。
- `seam_judge.py` 已用真畫序;`order()` 本身**未改**(多個工具依賴,改了要全閘重跑)→ 列為後續 (p3)。

## 裁定(rig_v81)
| 孔 | px | dF / dB | 裁定 | 收? |
|---|---|---|---|---|
| sash_train ×5 (217,697)(128,713)(225,783)(204,810)(217,813) | 41 | 0.7–4.8 / ≥1.4(多 ambiguous:sash 與 tails 色近) | 孔色≈本件、無結構 → 殘孔 | ✅ |
| sleeve_left (140,393) | 10 | 4.0 / 21.5 | leftover | ✅ |
| hand_left (178,457)(179,459) | 7/9 | 5 / 3–6(ambiguous) | 位於原圖白髮絲被移除的重設計區(dCO 27–31,原圖不適用);setup 目視 = 本件淺色外輪廓上的暗點 → 殘孔 | ✅ |
| sleeve_left (184,452) | 6 | 6.3 / 8.8 | 同上,但全閘 **AC1f ❌**(歸 sleeve 後成本件 self_edit ΔE 62.5 vs 原圖白髮絲;v80 時透出的是 manifest 外 rest_* 層,近似合成看不到) | ❌ r3 排除 |
| sleeve_left AC12v 帶內 5 孔 | — | leftover | 參照飢餓風險(chunk432) | ❌ 排除 |
| hair_main (179,350) | 6 | 24.9 / 8.0 | **seam** | ❌ 保留 |
| hair_under2 ×2 | — | — | 底墊件在最後面,setup 不可見 | ❌(且還原 v80 的 2px) |

quick(畫序修正前 c2,含 hair_under2):AC5t_r 旗標數 107→105 / 120→118 / 117 / 110(rate +.001–.003 = 曝光分母);變化區閃爍四動畫皆降(15.2→14.25、10.02→9.17、15.23→14.63、11.47→10.29)。

## 全閘結果
- r1(含 sleeve (184,452)):379 項只 **AC1f ×4 ❌**(同一 6px 塊);AC1m 4/4、setup 0。
- r3 排除該孔 → 四動畫 AC1f 重跑 ✅、真渲染 setup vs v80 0px;gate_table **379 項 0 回歸**(Idle AC9r 改善)→ **rig_v81 final**。
  (其餘 375 項沿用 r1 量測:r3 只把 6px 還原成 v80 狀態。)
- quick:AC5t_r .108/.086/.069/.049(旗標 105/118/117/110 ≤ v80;rate 上升 = 曝光分母);變化區閃爍 15.24→14.25 / 9.75→8.85 / 14.7→14.11 / 11.56→10.46。

## 教訓
1. **近似合成(manifest parts)≠ 真 setup**:z=0 底墊在最後、rest_* 不在 manifest。任何「畫到該件為止合成色」的改歸屬,孔下若是 rest_* → 實際 setup 會變;要嘛用真渲染 PER_SLOT 幀取色,要嘛靠 AC1f/setup 閘兜底。
2. AC1f(本件 self_edit vs 原圖)會抓「重設計區被歸屬」的像素 —— 原圖已被刻意移除的內容區,孔歸前件要先查原圖是否在該處有被移除的物件。
