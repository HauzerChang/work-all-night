# rig_v44(chunk382)— AC12g 未記錄回歸修復(v41 起 149px 異件碎塊)+ 閘表盲點補 + AC5x 進 all4.sh

綁定 / cfg 參數 = rig_v43;只換 layers(`build.sh` 逐位元重現)。

## 發現:AC12g 從 v41 起 ❌,閘全表看不到
- `s4_foreign_island.py --dry` 的 AC12g / AC12g_r 布林只在 run.sh 的 stdout 組出來,**不寫進 json** → `s4_gate_table.py`(只收 json 內 `AC*` bool)看不到。
- committed eval `moved_px`:v35–v40 = 0,**v41/v42/v43 = 149**(38 塊)。成因 = v41 `s4_wrong_top_fix` 多層清除隱藏補料後,殘下的小塊變成 O 的孤島、坐在下層件上(leg_right→boot_left 59、head→choker 34、head→hair_front_right 14、leg_left→boot_left 11、sleeve_left→hand_left 10 …)。
- 修盲點:`s4_foreign_island.py --gate-key AC12g|AC12g_r [--gate-max 4]` 把布林寫進 report;v44 run.sh 已加。全 run.sh stdout 閘 vs 閘表 key 逐一比對:其他閘皆在 json(只有 AC12g/AC12g_r 漏)。

## 修法:`s4_foreign_island` 不動點
同 pass 內多件互搬會衝突(leg_right 碎塊清掉後,leg_left 碎塊又 O-over-S 合成到同一像素:α 255→176)→ 每 pass 後重建 + setup 逐件渲染(Idle 1 幀),再跑下一 pass。

| 輪 | 內容 | AC12g moved_px(四動畫) | 閘全表 vs v43 | 結果 |
|---|---|---|---|---|
| v43 | — | **149 ❌** | — | 基線 |
| r1 | 1 pass | 10 ❌ | 0 回歸(200) | 續 |
| r2 | 2 pass | 2 ✅ | 0 回歸 | 續(求 0) |
| **final** | 3 pass(第 4 pass 0 → 停;`build.sh`) | **0 ✅** | **0 回歸**;AC1m_r Idle/HT/Arm ❌→✅(new_max 0) | **final** |

- setup 不是逐位元同:變 149px,全在碎塊處;v43 渲染這些處 α≈196(半透明孤島)→ v44 255;**每個變化連通塊的 RGB 都更接近原圖**(ΔE 均值 23.9→16.1)。
- 動作幀每幀 ~410px 變化 = 碎塊改跟下層件走(預期)。
- AC5x(新 All/ac5x.json):✅ worst hair_front_left 33(同 v43);Σ曝光擬態 1222→1213、幀加權 27620→27025。
- AC1m:wrong-top 0,AC1m_r new_max 0(v43 為 1)。

## 目視
`cmp_v43_v44.png`(RGB、忽略 α;src|v43|v44|差異):靴口上緣 / 領結周的碎塊處。差異細微:Arm f12 靴口上緣淡線變乾淨,頸部幾乎相同,無新硬邊。
⚠️ 綠底 α 合成看會誇大(v43 碎塊 α≈196 顯成綠細線)——渲染 α 是 blend 假象(chunk379),判讀以 RGB 為準。

## (g) AC5x 進 all4.sh
`all4.sh` 尾端(wait 後)跑 `s4_exposure_census.py` → `eval/<tag>/All/ac5x.json`(放在 `All/` 讓閘表收得到),約 90 秒。

## 重現
`rig_v43/all4.sh final <rt> /tmp/w43 <ref>`(REF 給不存在目錄會在 s4_render_holes 崩:先跑一次 → `cp -r /tmp/w43 /tmp/w43ref` → 以它當 REF 重跑)
→ `bash rig_v44/build.sh /tmp/w43 <rt> /tmp/b44`(輸出 = layers_final,`foreign_island_report.json` 記各 pass)
→ `rig_v44/all4.sh final <rt> /tmp/w44 /tmp/w43`(`NODE_PATH=$(npm root -g)`)→ `python tools/mesh_gen/s4_gate_table.py rig_v43/eval/final rig_v44/eval/final`
→ AC1m:`bash rig_v42/ac1m.sh rig_v44/cfg_final.json /tmp/w44/final <rt> /tmp/w43/final`(ref 需先對 v43 跑過 ac1m.sh)。
