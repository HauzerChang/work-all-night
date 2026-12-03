# 路線 A：用美術分層 PSD 綁骨（Symbol_M4 美術版，2026-12-03 交付）

有美術拆好的分層 PSD 時走這條：不用切圖、幾乎不用補圖，品質最好也最快（M4：平圖路線 26 輪，這條 6 輪）。
參考實作：`assets/m4_reference/art_layers.py`、`make_fx.py`、`build_rig_art.py`、`psd_spec_art.py`、`eval_rig.py`、`make_board_m4_art.py`。
動作節奏共用平圖版 `build_rig.py` 的 `PARAMS`，`build_rig_art.py` 只覆寫差異。

## 什麼時候走這條
- 開工第一題就問「有沒有美術分層 PSD」。有 → 這條。
- 只有平圖但結構複雜（多個被遮住的件、轉動件、暗色內腔多）→ 先問能不能請美術拆，或只拆有爭議的幾件；
  AI 自己拆的歸屬一致率只有 95.8%，錯的都在最難的地方（嘴腔、腳根、殼緣下）。
- 拿到 PSD 先合成一次和原圖比（M4：平均差 0.16、alpha IoU 0.9999），確認是同一張圖的完整拆件。

## 步驟（M4 指令）
```
python scripts/art_layers.py ../美術拆圖/Symbol_M4(拆).psd layers_art      # 匯出圖層＋manifest.json＋art_geo.json
python scripts/make_fx.py layers_art fx_art                                   # 眼光、玉紋光、掃光（程式特效）
python scripts/build_rig_art.py --layers layers_art --fx fx_art --out ../output/Symbol_M4 \
       --atlas-scale 0.2 --unit 0.0891 [--src ../Symbol_M4.png] [--params 覆寫.json]
node scripts/render.js ... (PER_SLOT=1) → python scripts/eval_rig.py ...      # 驗收，見 preview-and-viewer.md
python scripts/psd_spec_art.py layers_art fx_art ../Symbol_M4.png psd_work_art
node scripts/psd/export_psd.js psd_work_art/spec.json ../output/Symbol_M4/Symbol_M4_分層.psd
```
開發時 `--out` 指到 `output/board/<版本>/` 給看板當候選版本；批准後才輸出到 `output/<symbol>/`。

## 1. 匯出圖層（`art_layers.py`）
- `ID` 表：美術圖層名 → (slot id, 腳, 段)。**換圖示要重寫這張表**（M4：`Inner_Body→under`、`Face_Armor→head`、`Eye_L→eye_L_img`、
  `Front_Blade_L→fang_L`、`Front_Blade_L_2→fang_L_arm`、`Leg_L_Mid_2→L2_up`、`Leg_L_Mid_1→L2_lo`、`Claw_L_Mid→L2_claw`…）。
  美術的命名不一定規則（M4 右中腳是 `Leg_R_Mid` 不是 `_2`），逐層核對。
- 每層裁切存 PNG；`manifest.json` 記 offset、size、**繪製順序＝美術順序（由下往上）**、`size`（原圖尺寸，`build_rig_art.py` 讀它）。
- 關節幾何 `art_geo.json`：
  - 關節＝相鄰兩段 alpha 重疊（先膨脹 5px）的質心；不重疊時取最近點。
  - 腳根＝大腿上離膝最遠的點；爪尖＝爪上離踝最遠的點；後腳只有兩段（腳＋爪）。
  - 眼睛中心＝眼睛圖層質心；倒牙尖＝刃上「支點以上」離支點最遠的點。
  - 檢查支點有沒有落在安裝臂裡（`fang_pivot_in_arm`）。M4 算出的倒牙尖和使用者手標位置差 5px 內。

## 2. 綁骨（`build_rig_art.py`）
- 每個美術圖層一個 slot、剛體 region（美術在關節畫了圓頭互疊，不用 mesh；json 從 45KB 降到 18KB）。
- 骨架：`root → body → shell / head`；`head → eye_X`（眼光，會縮放）＋`eye_X_img`（眼睛本體，不縮放）；
  `head → fang_X_mount`（整體上移）`→ fang_X`（轉動）`→ fang_X_tip`（量測用）；
  腳 `body → X_up → X_lo → X_claw`，IK 只接大腿＋小腿（M4：L2/L3/R3 IK，L1/R1/R2 FK，`bendPositive` 由根→膝→踝的外積決定）。
- 繪製順序＝美術順序，特效插在對應件後面（掃光、玉紋光在背甲後；眼光在頭後），墊底在最下面。

## 3. 美術版仍會露縫的地方（M4 實測，6 輪修完）
| 症狀 | 根因 | 解法 |
|---|---|---|
| 眼睛跟著眼光縮成一半 | 眼睛圖層掛在會縮放的眼光骨 | 眼睛本體另開不縮放的 `eye_X_img` 骨 |
| 大腿張開時根部和頭殼之間露背景 | 原圖被腿擋住，美術沒畫 | `root_backing`：腳根 90px 內、大腿膨脹（51px 橢圓核，約外擴 25px）的範圍，填核心暗層顏色（暗部中位數） |
| 轉動時刃側露出一塊暗色 | 安裝臂掛頭、不跟著轉 | 臂掛在刃的骨上一起轉；整體上移改用父層 `fang_X_mount` |
| 上移後刃下半段留下暗色殘影 | 墊底蓋到移動件自己的舊位置 | 倒牙墊底只放「支點以上」（刃上半段，線寬 140） |
| 靜止時墊底露出、IoU 下降 | 墊底超出原剪影 | 墊底 ∩ 原剪影（閉運算 15px 再內縮 5px），扣掉核心層／背甲／頭已蓋住的地方 |

墊底存成 `layers_art/root_backing.png/.json`，分層 PSD 放在「身體核心」群組。

## 4. 動作覆寫（看板決定的值）
- `fang_open`：支點移到刃中段後擺動半徑約減半，14° 時尖端盤面位移只有 3.9px（門檻 5）→ 改 18°。
- `fang_up`：蓄力時兩牙上移 22px（原圖 px）、0.62 起回位（使用者在看板備註＋選 22 而不是 40）。
- 其他節奏不動，改值用 `--params 覆寫.json` 做候選版本放上看板比。

## 5. 結果（M4）
AC1 首尾色差 3.03／IoU 0.992、接縫最大 7px、倒牙尖盤面位移 6.9px、不出格、兩尖不交叉、曲線不煞車；
36 骨、31 slot、atlas 512×512；分層 PSD 30 層（美術 25＋墊底＋特效），合成和原圖平均差 0.19。
