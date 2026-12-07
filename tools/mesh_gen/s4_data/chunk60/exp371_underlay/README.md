# exp371_underlay(chunk371)— AC3s 長期 ❌ 分解:cluster A 底墊實驗(**未採用**,final 仍 `rig_v33`)

## 分解(v33 final,四動畫 AC3s 失敗元件逐一鄰件探針)
| cluster | 位置 | 鄰件 | 佔失敗 | setup 下由誰蓋 |
|---|---|---|---|---|
| **A** | x24–74, y270–345 | hair_under(feather α<128)/ tails_mass / hair_main | Idle/HT/Arm 全部、Swish 大半 | tails_mass |
| B | x103–128, y405–418(Swish f16–17) | sleeve_left / tails_mass | Swish 最大塊 160 | tails_mass |
| C | x188–204, y485–500(Swish f04–07) | hair_under2 / leg_left / sleeve_left | Swish 小塊 15–25 | tails_mass |

## 輪次(seam_sum:Idle / HT / Arm / Swish;v33 = 179/392/366/885,AC3s 0/4)
| 輪 | 內容 | seam_sum | AC3s | 判定 |
|---|---|---|---|---|
| r1 | `s4_underlay_solidify.py` hair_under feather 加實(solid 5) | 47/403/120/885 | 0/4 | 縫移到 hair_under bbox 外(y>332) |
| r2 | `s4_underlay_grow.py` 依 4 動畫接縫足跡外擴(r3/feather3/no-pink) | 17/180/39/558 | Idle ✅ Arm ✅ | — |
| r3 | 底墊改綁 chest / hip | 19/582/39/753、12/529/82/902 | — | 更差,留 hair_main |
| r4 | 第二輪外擴(收斂:足跡 651→223) | 18/164/40/450 | Idle ✅ Arm ✅ | 全閘跑:其他閘不退 |
| 保留驗證 | 外擴不含 HT 足跡 → HT | 180 | — | 與含 HT 同 → 不是對閘過擬合 |
| **目視** | 綠底 Idle f00(`eval/cmp_idle_v33_v34_bg.png` 第 4 格) | — | — | **尾巴輪廓外露出實心暗塊**,既有閘全漏 |
| AC14u | 新建 `s4_underlay_leak.py`(底墊露在其他件 close15 輪廓外) | 漏量 v33 627/1936/1170/4421 → r4 3778/10939/6752/24918 | ❌ | **r4 否決** |
| r5 | 第三輪外擴(`--verts` 逆仿射回 setup 座標) | 18/335/40/619 | — | 底墊自身圍出新縫 |
| r6 | `s4_underlay_prune.py` 剪掉「任一幀外漏」的外擴像素 | 47/220/120/863 | 0/4 | 增益幾乎全沒,漏量仍 2×(r1 加實本身就漏) |
| r7 | `s4_behind_extend.py` tails_under = 尾巴在髮後的延續(同 tails 徑向鏈) | 261/921/512/438 | — | 新縫 + Swish 時間軸被改(chain 順序副作用),不可比 |

## 結論
- 外擴像素 2614 中 1521 會在某幀外漏;加實像素 191 中 171 外漏 → **同一批像素在一相位補縫、另一相位外漏**,綁頭骨的底墊無解。
- cluster A 像素離 setup 透明背景 ≤13.4px(中位 6–8)→ 是髮/尾之間**既有背景口袋隨頭鏈 vs 髖鏈視差變寬**,不是部件裂縫。
- 下一步候選:AC3s 對「setup 背景口袋 ≤N px 內的變寬」做排除(需正/負對照校準:正 = 合成切縫,負 = 本 cluster A)或接受為天然視差;AC14u 加入 run.sh 當底墊回歸閘(參考 = 上一版)。

`build.sh` 可重現 r4 layers(=r4 逐位元相同),`results.json` 全輪數字,`eval/ac14u/` v33/v34 漏量。
