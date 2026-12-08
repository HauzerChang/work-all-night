# S4 chunk378:寬口袋補滿、補縫色陷阱、透明縫回歸閘 AC3g

## 結論
1. **原圖是暗調圖**:背景 Lab-L≈2–6,膚色只有 ≈30–35。判「件內真洞 vs 背景」用 **口袋元件內原圖 L 中位數 ≥13**(相對值),不要用絕對亮度。
2. **口袋要整塊補**:只補可達的邊緣(k15/測地)會把口袋縮成封閉孔 → AC3g/AC9r 抓。用 k21 + `--whole`(沿 gap 由已指派像素逐圈繼承件別)。
3. **動態口袋不能單件補**:夾在相對運動件之間(袖|裙|腿)的口袋,補給任一件都會跟它走 → 動作中重開/拉出異色(AC3p×5–8、AC3s_c、AC9c、AC12d 退)。`--avoid sleeve_left` 整塊不補。
4. **補縫色陷阱**:縫在原圖常是**暗溝**。給「會擺動的前件」(sleeve_left)用原圖色 = 把暗溝綁在袖上帶到亮處(AC12d)。這種件改 TELEA 自身色(`--own-for`);不擺的件原圖色仍最好。
5. **補 setup 孔/縫會讓以 setup 為基準的閘假 fail**(AC9r `setup×1.5`、AC3p 天然縫扣除)。一律加 REF 版:每幀「新」像素(不在 REF 同幀 1px 內)≤12。
6. **AC3g 只算 REF 不透明 → 候選透明**:補口袋後殘餘口袋變窄落入 close9,α 沒降卻被當新縫(`--any` 保留舊定義只報告)。
7. **改版必做布林閘全表比對**(eval/final/<anim>/*.json 內所有 AC* 布林):chunk377 漏看 AC12d 回歸就是因為只看摘要。

## 指令
- `python tools/mesh_gen/s4_seam_regress.py <fr> --ref <ref_fr> [--png o.png]` → AC1g/AC3g(`new_any_max` 為舊定義)
- `python tools/mesh_gen/s4_render_holes.py <fr> --ref <ref_fr> --ref-tol 12` → AC9r_any
- `python tools/mesh_gen/s4_setup_gap_fill.py <L> <out> --setup <setup.png> --order <slots> --assign upper --geo --color src --k 21 --dil 10 --src-lmin 13 --whole --skip sleeve_left --avoid sleeve_left`
