# S4 chunk376:修正版曝光下的隱藏區重補 + α 裂縫盲區

## 結論
1. **曝光修正後要重跑補圖**:chunk375 曝光 +21% 的新增區(主要在髮下/hair_under2 上方)有沒補過的輪廓暗線與前件殘留 → AC5t 三動畫 ❌。四動畫曝光**聯集**跑一次 patch_fill(rig_v6 參數)即全過(0.083–0.11 / 門檻 0.137)。
2. **併回隱藏改動要用「渲染合成 α」而非 manifest α**:manifest 的 hidden 以圖層 α≥128 算,但 hair_main 等 mesh 不一定畫到所有 layer α 像素 → 175 px 看似被蓋其實在 setup 可見。`s4_hidden_merge.py --opaque 250 --setup-slots <fr/slots>` 用 `setup_<slot>.png` 的 Π(1−α) 判定,setup 差 0。
3. **α 裂縫是曝光圖盲區**:曝光圖/紋理閘只追 α≥128 像素。SAM 切件在前件交界留 1px α≈0 斜線 → setup 透出底墊(看起來像髮緣黑線)、件擺動時變成**移動的黑斷線**。偵測:close7(α)−α>30 & close≥200 & α<128。
4. **α 裂縫補實要限交界件**:全件補(1451 px)會動到 boot/sash 切線(AC11c/AC11r slip、AC3s_c、AC9c 退)。只補距 hair_main ≤2px 者(179 px)無退化;setup 變 173 px 但更接近原圖(L1 54.5→17.8)→ 「setup 差 0」原則可放寬為「setup 差只允許往原圖靠」。
5. **AC3s「攜帶天然縫」扣除會被裂縫連通放大**:裂縫是 setup 天然縫 → 與它相連的背景口袋整片被扣。修掉裂縫後口袋重新被計(Swish AC3p core 329→1275,渲染 817 px 中 11 px 有變化)。看到 AC3p 跳升先做「新增元件處渲染是否變化」檢查,再判定是否回歸。

## 指令
- `python tools/mesh_gen/s4_exposed_hidden.py <L> <spine> <verts_all> <fr> --out e.npz --alpha-crack 7`
- `python tools/mesh_gen/s4_alpha_crack_close.py <L_in> <L_out> --near hair_main [--k 7 --dil 5]`
- `python tools/mesh_gen/s4_render_foreign.py <fr> --spine <spine>`(AC5f 異色 / AC5cv 可見細暗線,excess 對 f00)
