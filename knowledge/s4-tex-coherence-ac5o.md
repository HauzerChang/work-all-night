# S4:紋理相干崩塌閘 AC5o + 沿流向 LIC 修補(chunk388)

## 問題
tails_mass 中央(~x150–210, y420–480,袖下曝光 H)的 patch_fill/EM「mosaic」:4–12px 碎塊拼貼,毛束被切斷。
chunk387 已證邊緣統計(階梯/均差/方向選擇梯度)對 ≤24px 軟方塊不可分。

## 負結果(勿重走)
| 嘗試 | 結果 |
|---|---|
| tile vs 外環**方向差**(`s4_tex_break.py`,結構張量雙角,T 8/12/16、環距 1/2)| 合成方塊召回 0.03–0.48(天然毛束轉彎大,p99 門檻高)|
| 短軸向線密度(axis_lines run 4–6)| 合成 mosaic 反而**比天然少**(天然 tails 有水平毛束)→ 召回 0 |
| 每 tile 平坦比例 / 峰度 / p90:p50 | mosaic 與天然重疊(hf_inject 已加噪)|
| 大塊相干搬移(`s4_coh_refill.py`:cell 32–64、Poisson/平滑膜/方向場 SSD、禁重用)| low tile 51 → 44–54:搬來的相干片與周圍流向相衝,接縫 tile 變新 low(清 36、新生 35)。seamlessClone 還會把相干從 0.51 拉到 0.36 |

## 判據(`tools/mesh_gen/s4_tex_coh.py`)
相干 c = |(Jxx−Jyy, 2Jxy)|/(Jxx+Jyy),J = G_ρ4 * ∇L∇Lᵀ(Lab-L,σ 0.7),12px tile 平均。
天然毛束 c 高(tails V p50 0.70),碎塊拼貼 c 崩(合成 B4–B12 0.23–0.40)。
thr = 同件 V tile p5;AC5o(每件,H tile ≥10)= 曝光 H low 比例 ≤0.10 且最大群 ≤ max(4, V 群)。
校準(36×36 合成 mosaic,窗內 ≥5/9 tile low):tails B4 1.0 / B6 0.98 / B8 1.0 / B12 0.78,天然 0;hair_main 1.0/0.93/0.8/0.28;skirt 0.85/0.53/0.28/0.05(低相干布紋鑑別力弱)。
v49:tails 51/221 tile low(0.23)、群 26 → ❌(目視 = mosaic 區 + 其下方袖下曝光區)。

## 修法(`tools/mesh_gen/s4_flow_smooth.py`)
1. 流向場:ρ8 大尺度結構張量(大尺度把碎塊平均掉 → 周圍真實毛束流向)。
2. 沿流線(逐步沿局部方向走)1D 高斯平均(σ_along 3、±8px),垂直方向不模糊;2 次。
3. 補回高頻:LIC 白噪聲(沿同流向)高通,幅度 = 同件 V HF std(8.4)× 1.0 —— 沒這步 AC5p 平塊 ❌(rate 0.15)。
4. 只 H、s4_hidden_merge α≥250(setup 逐位元同)。
結果:AC5o low 51→9(0.04)、群 26→3;AC5p rate 0.004 ✅(HF 比 med 1.06)。
獨立尺度(σ1 ρ8)low tile 相干中位 0.25 → 0.46(V p5 0.33 / p50 0.66);LP(σ4)ΔE 中位 1.2 → 不改色。
hf 0.8/1.3 也過;1.0 HF 比最接近 1。
