# 平圖（無分層 PSD）拆件＋補圖＋上骨 實戰流程（Symbol_M4 驗證，2026-12-02～03）

參考實作：`assets/m4_reference/`（M4 專用常數在 `geo.py`、`seeds.json`，換圖要重描）。
Python：opencv-python-headless、numpy、scipy、pillow、psd-tools（**環境建在專案內，例如 `m4/.venv`，不要放暫存區**）；渲染用 Playwright Chromium＋spine-webgl 3.8。

## 0. 先確認結構（見 collaboration.md）
用結構標記工具出「結構確認單」：部件清單草稿（照 artist-xval-lessons.md 的 house style）、支點、動作方向、z 順序、不確定處的問題卡。負責人員一次改完送出後才開始切。

## 1. 切件（`segment.py`）
- `seeds.json`：每個部件沿中心線畫種子折線 → watershed 貼齊暗線。
- `force`：watershed 沿高光切錯時，用多邊形把像素從 A 強制歸給 B（附 `tag` 說明來源，例：使用者黃線）。
- 盤點（每輪必跑）：`audit_seg.py`（分錯碎塊／沒有暗線支撐的弱邊界／圖層浮空碎片）＋ `audit_all.py`（每段交界放大圖，逐段目視）。
- 典型錯誤：同一部位被分到兩層（R1 圓柱沿高光切開）、深色內腔分給盔甲件、外框暗線分給後件。

## 2. 補墊（`make_layers.py`，CPU 底版）
- 每件 = labels 像素＋被前件蓋住的補墊區；TELEA 外推。
- 腳：補墊限「沿骨架線的圓柱範圍」＋「腳根 70px 內且在殼/頭底下」；只留和本體相連的補墊（否則浮空碎片）。
- 嘴腔：只用暗色像素外推、往外漸淡；不要用凸包（凸包下緣是直線，張開會露出直邊暗板）。
- 身體核心暗層：柔邊、暗灰，鰲牙根貼頭 28px 內也要墊。
- 用 `fill_reveal.py` 把補墊塗色跑完整動畫，**量出實際會露出的補圖區**，只把露出多的交給生圖。

## 3. 生圖補圖（bridge，`bridge_prep.py` / `bridge_apply.py`）
- bridge 資料夾用 `assets/bridge/bridge_ctl.py find` 找（M4 用的是作者電腦的 `Desktop\bridge`）；第一次架、交任務、等結果見 `bridge-setup.md`。
- `briefs/00_style.md` 若是別的專案（共用 bridge 時常見，M4 當時是忍者 demo），任務單要寫不適用；系列規範從 `assets/bridge/parts_style_template.md` 起，實例 `assets/m4_reference/bridge_briefs/m4_parts_style.md`。
- 輸入＝零件放純洋紅底、等比放大到 1536×1024；遮罩白＝只能畫這裡；附原圖參照。M4 四次任務 GPT 遮罩外 **0 像素變動**，不需對位。
- 貼回：只取遮罩內；跳過 GPT 留空的洋紅（Poisson 時當 Neumann，否則解出亮綠斑）；縮圖時被洋紅染到的像素不採用；**去洋紅溢色**（R、B 都高於 G 25 以上 → 壓回 G+12）。
- 任務單要講清楚結構（「倒牙尖底下沒有關節/軸座」），並要求隱藏區**平滑延續、低細節**（GPT 會自己加花樣）。

## 4. 上骨與動作（`build_rig.py`）
- 腳：2 骨 weighted mesh，IK 目標掛 body；**大腿貼在殼緣下的後腳改 FK**（IK 會轉整條大腿把殼緣下拉開）。
- 以中段為軸的件（倒牙）：支點用 `geo.py` 的 PIVOT，另加尖端量測骨，驗收「兩尖不交叉」。
- atlas：預乘後縮圖再還原，透明區只留 2px 自身色（否則勾預乘時邊緣亮塊）。

## 5. 驗收
`render.js`（PER_SLOT=1）→ `eval_rig.py` → `motion_metric.py`，閘門、對照組、盲點、找瑕疵工具、線上檢視器都在 `preview-and-viewer.md`。
平圖版 M4 的收斂過程（13 輪本機驗收＋6 輪線上檢視器）：縫從 795px 降到 1px；主要轉折是「IK 目標掛 body」「基準剪影跟 body 變換」「補墊限凸包／圓柱」「三腳步態」。

## 6. 交付
`psd_spec.py`＋`psd/export_psd.js` 出分層 PSD（部件含補墊／補墊區域標示／原始切件／原圖／特效），psd-tools 重開逐層核對；`make_gifs.py` 出盤面 1x/2x GIF；`make_preview.py` 出單檔預覽頁。

## 7. 有美術分層 PSD 時
改走路線 A，見 `artist-psd-rebuild.md`（M4：平圖路線 26 輪，美術 PSD 重建 6 輪就交付，json 45KB → 18KB）。
平圖路線做出的東西不會白費：動作參數 `PARAMS`、`geo.py` 的支點、`eval_rig.py` 都直接沿用。
