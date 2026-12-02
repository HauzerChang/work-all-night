# S4 rig_v6:隱藏區紋理(AC5)— 曝光圖 + 紋理閘 + exemplar/EM 補圖 + 半透明裂縫 (chunk 343, 2026-12-02)

承 `s4-rig-v5-swish.md`(AC5 未解:Tail_Swish 左上尾尖擺出時露出髮下底墊拉絲)。bridge 第三輪仍未回 → 走 STATE_S4 下一步 (2) AC5。
結論:**「隱藏補圖品質」要先知道哪些隱藏像素真的會被看到,再用可校準的紋理閘量;最醒目的「裂線」其實是 α 不是 RGB。**

## 新工具
| 檔 | 用途 |
|---|---|
| `s4_exposed_hidden.py` | **曝光圖**:slot 貼圖像素經 mesh 三角 affine 前向映射到每幀,未被其他 slot(α≥128)蓋 → 可見。hidden ∩ 任一幀可見 = exposed。Swish:hidden 65 250 px 中 **34 198 px 會被看見**(尾巴相對袖子滑 ~50px)。 |
| `s4_texture_gate.py` | **AC5t 紋理閘**(16px tile;Er = 高頻能量/參考中位數、coh = 結構張量一致性;門檻 = 同件可見區 tile 的 p2/p98)。flag:dead(TELEA 糊)/crack(Er 過高=裂線硬邊)/streak(coh 過高=拉絲)。AC5t:exposed flag 率 ≤ 2× 參考自身 flag 率。`--calib` 內建正負對照。 |
| `s4_patch_fill.py` | **exemplar 補圖**:Criminisi 初值 → **Wexler EM**(密集 patch NN by BLAS + 高斯加權投票)。目標 = gate flag tiles(外擴+形態平滑)∪ `--foreign`(曝光隱藏區顏色離可見區 k-means 中心 > p98)∪ `--residue`(前件邊 ≤N px 細暗線 + 曝光隱藏區全部細暗線)∪ `--alpha_close`(**半透明裂縫**)。只動 setup 時被前件蓋住的像素。附 **AC5b**(目標區邊界亮度階梯 p90 ≤ 1.5× 天然基線,只量會被看見的一側)。 |
| `s4_render_crack.py` | **AC5c 渲染空間裂線計數**(per-slot 渲染 black-hat 細暗線,≥3px 連通)。 |
| `rig_v6/fill.sh` | final 補圖一行重現(md5 相同,deterministic)。 |

## 校準(先證明閘可信才用)
- AC5t calib:neg 原圖 0.027 ≤ gate 0.147 < pos TELEA 0.595 / pos 裂線注入 0.892 ✅。
- 低高頻閘單獨用會漏:真實缺陷 Er 反而**過高**(裂線 2–3.2×),故雙邊門檻;coh 對 TELEA 洞不敏感(0.59 vs 0.70)但抓得到長直拉絲。

## 輪次(紋理側;rig 幾何/動畫參數與 rig_v5 final 完全相同)
| 輪 | 改動 | AC5t rate | AC5b bstep(≤34.4) | 渲染裂線 mean(Swish) | 其他閘 | 判定 |
|---|---|---|---|---|---|---|
| r8(rig_v5) | 基準 | 0.195 ❌ | 51.8 前 | 86.7 | 全同 | — |
| p1 | Criminisi 9px,tile 目標 | 0.082 ✅ | 45.0 ❌ | — | — | **閘盲點**:目視方塊,AC5t 看不到 → 加 AC5b |
| p2 | patch13 + 平滑目標 + Poisson | 0.05 | 36.6 | — | — | 仍小方塊 |
| r1 (p3n) | + EM 4 輪(無 Poisson) | 0.107 ✅ | 33.1 ✅ | 65.6 | AC1–AC9 = rig_v5 | 方塊消失;皮膚鬼影消失;裂線仍在 |
| r2 (q2) | + foreign 948px + residue 209px | 0.107 ✅ | 34.9 | 34.4 | 同 | 裂線減半,目視仍有虛線 |
| r3 (q6) | + 曝光隱藏區細暗線 303px | 0.101 ✅ | 34.3 ✅ | 34.4 | 同 | **目視裂線仍在**→ 反推定位:RGB 已乾淨,**α 136–182** |
| r4 | + alpha_close(guard = ~vis) | 0.119 | 36.1 | — | **AC3b ❌**(setup_gap 3634→2335) | bug:α<128 的 setup 可見縫被補 |
| **r5** | alpha_close guard = 前件覆蓋 | **0.094 ✅** | 36.4 ❌(邊際) | **27.9(−68%)** | AC1 0.59/IoU1、AC2 0、AC3b ✅、AC3s_c Swish 17 / **Idle 8→1**、AC4 ✅、AC7 0、AC8 ✅ | **採用** |

## 教訓
1. **閘盲點三連**:tile 內統計看不到方塊邊界(→ AC5b);RGB 裂線偵測看不到 α 裂縫(→ alpha_close,反推定位才找到);black-hat 門檻(>45、周圍>120)對中間調裂線太嚴 → 量化指標下降但目視仍在時,**用 vertex dump 反推渲染像素回貼圖**是最快定位法。
2. **「看不見」要以前件覆蓋定義,不是「非可見」**:α<128 的像素不屬於 vis 也不屬於 hidden,可能是 setup 可見的天然縫。改它會動 AC3b(r4)。
3. 自寫 Jacobi Poisson(只用目標內梯度)反而讓邊界階梯變大(33.1→35.2)→ 不用;EM 投票本身已平滑接邊。
4. hidden 區保留原圖身體像素(皮膚/裙)→ 尾巴滑開即「鬼影」;foreign 色彩偵測(可見區 k-means p98)可自動抓。

## 未解
- **AC5b r5 36.4 > 34.4(邊際)**:alpha_close 擴大目標區 → 邊界變長;r3 過但有裂線。目視以 r5 為佳,5 輪預算用完,留下輪(可試目標區邊界羽化投票)。
- 殘留:孤立暗點(更深的 α 洞,AC9 範疇但 AC9 只補 close15 內洞)、手部亮色輪廓殘線(white-hat 版 residue 未做)、尾尖頂端**水平直切**(形狀未補完 → bridge 單條尾巴或 shape completion)。
- 只做 tails_mass;sash_train/sleeve_left/hair_main 的隱藏區未跑曝光圖。
