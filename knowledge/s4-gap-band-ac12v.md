# S4:蓋件夾縫帶閘 AC12v + 改歸修法(chunk389)

## 問題(STATE (p)「tails 曝光 H 裡的袖緣殘留線」)
目視 r2a:紗袖下 tails 層有袖口弧線,動作時露出。查因後**不是補料(H)問題,是切件歸屬問題**:
sleeve_left 袖口的橘色荷葉邊外條與袖身之間缺一條 5–8px 薰衣草紗帶(SAM 切袖時漏),這條帶落在 tails_mass 的 **V**(setup 可見)。
setup 下看起來完全正常;Tail_Swish/Arm_Sway 袖子一動,帶留在尾巴上 = 「袖口弧線殘影」,袖子本身出現透空縫(`rig_v51/cmp_v50_v51.png` 左)。
既有閘全盲:AC5x/AC5w/AC5p/AC5o/AC5b/AC5L 只看 H;AC12g 只看孤島碎塊;AC5x 還對 sleeve_left 紗袖豁免。

## 負結果(勿重走)
| 嘗試 | 結果 |
|---|---|
| AC5e「蓋件輪廓回聲」(`s4_contour_echo.py`):H/V 交界法線剖面 16px tile 平均 step/ridge,null = 輪廓平移進 V | null p99 被天然尾間邊緣撐高(tails step 43.7)→ 正對照召回 0.12–0.23;且殘影根本在 V 不在 H → 方向錯 |
| 夾縫帶色判用最近鄰色距 d_C vs d_P | 兩者都 0–3 Lab(色域大、NN 永遠近),無鑑別力 |
| 袖外 1–3px 外緣(rim)平衡 kNN 投票 | 所有件對的天然 AA 外緣 40–60% 像 C,袖口底緣 rim 不突出 → 不做 |

## 判據(`tools/mesh_gen/s4_gap_band.py`,AC12v)
每對 C 在 P 之上(setup draw order):G = close(C_α, 圓盤 15) − C_α ∩ P 的 setup 可見像素;
連通塊半寬 ≤6、面積 ≥30、夾住度(外擴 2px 落 C / 落 C∪P)≥0.55;
**平衡 kNN 投票**:C 帶旁 8px 可見像素 vs P 帶外 6–24px 環 V 像素,各抽同數(≤400),帶內像素 7-NN 中 C 比例 ≥0.65 → 像 C。
AC12v = 每對像-C 帶總面積 ≤60。校準(`rig_v51/ac12v_v50_calib.json`):正對照(C 輪廓內 4–10px 挖帶塞給 P)召回 **0.94**(33 例);天然帶投票中位 0.54。
v50:❌ sleeve_left|tails_mass 516(袖口帶 428 + 粉尾處 88)、sash_train|tails_mass 319(裙裾末端破洞裡的薰衣草毛)、hair_main|sleeve_left 37、hair_front_left|choker 49。

## 修法(`tools/mesh_gen/s4_gap_reassign.py`)
像-C 帶 → 像素原樣搬給 C(α255,只搬 P α==255;setup 合成 RGB 逐位元同),P 原處變 H:
TELEA r4 → `s4_flow_smooth`(ρ8、σa3、L8、2 次、HF 1.0、grow3 close5)沿流向毛束化(r2 TELEA+隨機 HF = 雜點,棄)。
段 B:sash 帶下 tails TELEA 混出 sash 色(AC5x tails 塊 8→35)→ `s4_mimic_fill --min-blob 20` → 15。
setup:RGB 全同;α 5px 254→255(舊袖 α 邊雙線性取樣,現邊已補滿)。

## 通則
- 「動作時露出的殘影」先問**在 H 還是在 V**:V 裡的殘影 = 切件歸屬錯,補圖閘永遠看不到;要用「被上層件夾住 + 色像上層」判。
- 色判用**平衡 kNN 投票**而非最近色距(大色域下 NN 距離沒鑑別力)。
