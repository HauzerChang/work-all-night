# rig_v32(chunk369)— AC12s 全對普查 + 異件碎塊歸位 AC12g

基底 `rig_v31/cfg_final.json`(cfg 只改 layers 路徑);layers = `rig_v31/layers_final` + `build.sh`(`s4_foreign_island.py --skip hair_main`,重產位元相同)。

## 動機(STATE_S4 下一步 2a)
chunk368 的 AC12s 只看 (sleeve_left, hair_main) 一對。新工具 `s4_speck_census.py` 把同一層級量測(HH 互補針孔 / ISL 小島坐在下層足跡)推廣到**全部 (下層 S, 上層 O) 對**。
校準:v30 (sleeve_left, hair_main) = ISL 123 / HH 167(與 `s4_arm_speck.py --layers` 逐值相同)、v31 = 0/0。
v31 普查:HH 只剩 leg_left 89(全 1px,**渲染層級**針孔:layer α 無洞 → `s4_speck_fill` 補 0,不可修於 layers)與小量;ISL 散在 tails_mass / tag_pendant / neck 等。
ISL 多數是同一小島在多個 S 重複計數 → 改「最上層下件」歸屬 + 顏色判別(`foreign`:小島原圖 Lab 與 S 外環 ΔE `dS` < 0.8·與 O 本體 ΔE `dO`,或 O 本體 15px 內不存在)。

## 新閘 AC12g(`s4_foreign_island.py --dry --skip hair_main`)
foreign 小島總 px ≤ 4。正對照:v30 dry 抓到 chunk368 已知缺陷 hair_main→sleeve_left 10/13 島、106/123 px(召回 86%,顏色判別漏 3 個近色小島);v31 = 149 px ❌;v32 = 1 px ✅(leg_left 1px 單點)。
S 不是 manifest 件(rest_*,來自 rest_fg)時只報告:tag_pendant→rest_torso 41px、hair_main→rest_head 6px(未動)。
⚠️ 閘與修法同規則(循環);獨立證據 = 渲染目視 `eval/cmp_foreign_island_v31_v32.png`(左 setup / 中 v31 / 右 v32)。

## 輪次
| 輪 | 內容 | AC12g px | hair_main AC6v2(Idle/HT ratio, lag) | 其他閘 | 結果 |
|---|---|---|---|---|---|
| v31 | REF | 149 ❌ | 1.41/0.062、1.36/0.032 ✅ | — | — |
| r1 | foreign_island 全件 | 0 | **1.18/0.043、1.18/0.021 ❌** | 同 | hair_main 3 個遠端雜點(1–2px,距本體 22–130px)被搬走 → hair_main mesh 末梢取樣改變 |
| r2 | r1 + `--skip hair_main` | 21(二階:上下兩件同位置碎塊) | ✅ 同 v31 | 同 | — |
| r3 | r1 + hair chain rot 1.4→1.7、phase 0.33→0.38(HT 3.5→4.3、0.25→0.30) | — | 1.11/0.053、1.14/0.026,Arm/Swish 也 ❌ | — | 棄:加大末梢角幅反而 ratio 降(末梢帶頂點不受 hr_tip 主導)→ 不在本塊硬調 |
| r4 | r2 + 迭代到不動點(下件搬走後上件改歸更下層) | 1 ✅ | ✅ | setup 差 82px | 搬入 α=255 → O 半透明島變不透明 |
| r5 | r4 + O-over-S 合成(保 rgb/α) | 1 ✅ | ✅ | **final** | setup 差 75px(>8),全在 v31 渲染 α≈200 處(tag 左緣、頸部雜點:mesh 覆蓋不足的透視),v32 變不透明;layer 在該處本就 α=255 |

final:四動畫 AC11c(nat)0、AC9c ✅(新塊 max 3px)、AC11r 0 regress、AC12s 0/0、AC12n 0、錨稽核 24/0、AC6v2 全 ✅、AC5h/AC12d/AC13f/AC10f 與 v31 相同(±0.004)。
AC3_holes / AC3s_seams 本就 ❌(v31 同);Tail_Swish 接縫總和 873→885(+1.4%)、單幀 f17 119→185 但 f18 38→0(相位抖動,總量持平)。

一鍵:`bash tools/mesh_gen/s4_data/chunk60/rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none`(REF;沒 REF 時 AC9c 那步會 set -e 中斷,但 fr 已產出夠用)→ `bash tools/mesh_gen/s4_data/chunk60/rig_v32/all4.sh final <rt> /tmp/w32 /tmp/w31`(需 `NODE_PATH=$(npm root -g)`)。
