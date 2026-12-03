# Symbol_M4 參考實作（2026-12-03 美術版交付）

1070s Symbol_M4（機關蛛）實際跑過的腳本。原專案（作者電腦，別人那裡沒有）`C:\Users\user\Desktop\1070s\spine-asset-request\m4\`（含 seg/、layers*/、bridge/、eval/ 等中間檔，`M4_交付報告.md` 有完整過程）。
Python 依賴：opencv-python-headless、numpy、scipy、pillow、psd-tools（環境建在專案內，例 `m4/.venv`）；Node：Playwright（渲染）、`psd/` 的 ag-psd（`npm ci`）。

## 腳本分類

| 用途 | 路線 A（美術分層 PSD） | 路線 B（平圖拆件） |
|---|---|---|
| 圖層 | `art_layers.py`（匯出＋`art_geo.json` 關節） | `segment.py`＋`seeds.json` → `audit_seg.py`／`audit_all.py` → `make_layers.py` |
| 補圖 | （`build_rig_art.py` 內建 root_backing 墊底） | `fill_reveal.py` → `bridge_prep.py` → bridge（`assets/bridge/`，見 `references/bridge-setup.md`）→ `bridge_apply.py`；任務單範例 `bridge_briefs/` |
| 特效 | `make_fx.py`（眼光、玉紋光、掃光） | 同左 |
| 綁骨 | `build_rig_art.py`（import `build_rig.py` 的 PARAMS 與工具函式） | `build_rig.py` |
| 分層 PSD | `psd_spec_art.py` → `psd/export_psd.js` | `psd_spec.py` → `psd/export_psd.js` |
| 看板 | `make_board_m4_art.py` | `make_board_m4.py` |
| 交叉驗證 | — | `xval.py`（有美術 PSD 時） |

共用：`geo.py`（座標常數）、`render.js`＋`harness.html`（渲染）、`eval_rig.py`（驗收）、`motion_metric.py`（曲線）、
`make_gifs.py`、`make_preview.py`、`cors_server.py`（線上檢視器餵檔）；
找瑕疵：`slotmap.py`、`hole_probe.py`、`seamview.py`、`sheet.py`；描座標：`zoom.py`、`gridcrop.py`、`cmp.py`（原圖 vs 疊圖並排）。
封存：`fang_prep.py`／`fang_apply.py`（誤解成倒鉤的版本，留作反例）。

## 換成別的圖示要改的

**共用**
- `geo.py`：格中心 `OX, OY`、`PIVOT`（各部件支點；轉動件支點用標記工具確認）、`FANG_TIP`；平圖路線還有 `LEGS`（根／膝／側）。
- `build_rig.py`：`NAME`、`PARAMS`（動畫節奏）、`LEG_ORDER`、`FK_LEGS`、`TRIPOD`。
- `render.js`：`NAME`；Playwright 會自動找（專案 node_modules → ~/.claude 底下其他 skill 附帶的），都沒有就在專案 `npm i -D playwright && npx playwright install chromium` 或設 `PLAYWRIGHT_PATH`；`harness.html` 要同資料夾的 `spine-webgl-3.8.js`（skill 內有：`assets/annotate/vendor/spine-webgl-3.8.js`，複製過去改名即可）。
- `eval_rig.py`：`GAME`（盤面縮放 0.0891）、`HALF`（渲染畫布半寬 786）、`LIM`（出格範圍 730）、第 22–24 行寫死的原圖尺寸 1108×1111 與格中心 554／488、門檻；`motion_metric.py` 要 spine-ai-editor skill 的 `curve_tools.py`（自動在 ~/.claude 底下找，或設 `SPINE_AI_EDITOR_ASSETS`）。
- `--unit`（盤面縮放）、`--atlas-scale`。

**路線 A**
- `art_layers.py` 的 `ID` 表（美術圖層名 → slot id／腳／段），美術命名不一定規則，逐層核對。
- `build_rig_art.py`：`P['fang_open']`、`P['fang_up']` 等覆寫（或用 `--params 覆寫.json`）；`--src` 原圖（限制墊底在原剪影內）；
  墊底參數（腳根半徑 90、大腿膨脹核 51、倒牙上半段線寬 140）；骨架是機關蛛專用（眼、倒牙、6 腳），別的形體要改骨架段。
- 圖片尺寸讀 `manifest.json` 的 `size`，不用改。

**路線 B**
- `seeds.json`：watershed 種子與 `force` 強制歸屬多邊形。
- `make_layers.py`：`Z`（前後順序）、`BLEED`、補墊範圍常數。
- `xval.py` 的 `MAP`（美術圖層 → 部件；可用 `--map` 傳 json）。

重跑順序：路線 A 見 `references/artist-psd-rebuild.md`，路線 B 見 `references/flat-decompose-playbook.md`，驗收見 `references/preview-and-viewer.md`。
