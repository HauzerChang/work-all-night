# S4 全件異件小島掃描(chunk 416,(i9))

## 目的
把 chunk415 `s4_speck_contrast`(只對 hair_main 單島)推廣到**每一件每個非最大連通塊**,用動畫曝光加權可見度排序,找出還沒處理的碎屑。

## 工具 `tools/mesh_gen/s4_island_scan.py`
| 模式 | 做什麼 |
|---|---|
| `census <layers> --json C` | 每件 α≥128 8 連通;非最大、≤400px 的島 → size / dist(離主體)/ cov(setup 被 draw-order 前件 α≥.5 蓋住的比例) |
| `tag <layers> <out> --census C` | 島 RGB → (B=30+9k,0,0)(件內序號 k≤24,α 不動),用 `quick_ac5t.sh` 渲染一次 → tag q |
| `dyn <base_q> <tag_q> --census C` | 每幀:件 slot 圖 tag≠base 解碼 k → exp(前件 α<.5)、flo(曝光且底下件 α<.5 = 懸浮背景)、dE(曝光島 vs 7×7 外環中位 Lab);score = Σ exp·dE;記 best 幀與質心 |
| `clear <layers> <out> --census C --keys part:k,...` | 清指定島 α(+同連通 AA 環) |

目視表 `s4_island_sheet.py <dyn.json> <base_q> <tag_q> <out.png> [--keys] [--cand-q]`(原樣 / 足跡描綠 / 候選)。
效能:每幀先算 slot α 前綴/後綴合成(否則 27 件 × 84 幀重讀 40 張 slot 圖,>10 分;快取後 90 秒)。

## 校準
- 正對照:sash_train#1 RGB 壓暗 60% → dE 6.2→**17.5**、score 21701→60206 ✅;其他島不變(除共用外環的鄰島 3c#1 12.7→15.4)。
- 方向性:hair_under3c#2 壓暗 → dE 16.1→5.9 —— 它本來就是**浮在深藍背景上的淺紫點**,壓暗反而融入。dE 是「對比」不是「改動量」,可直接當可見度。
- 與 chunk415 一致:hair_main 剩餘島(#2 5px)score 低、不在前 25。

## v69 結果(84 島 / 27 件)
- 前段大 score(fox_ears 額髮塊、leg_left/sash_train/belt/boot_left 縫隙墊料)= 已知、目視合理或已處理(411/412 改色)→ 不動。
- cov=0(setup 可見)的小點(choker#1、sleeve_left、hair_front_right)不能動(AC1b)。
- **新發現**:hair_under3a/3b/3c 底墊的小島在 Tail_Swish 中**浮在背景上**(flo=exp)成淺紫碎屑,dE 16–25 —— 底墊件本身的切圖殘渣。

## 修補(rig_v70)
- c1:清 10 島(cov=1、flo≥0.9·exp)→ Swish AC3p 438→435 但目視 3b#1/#2 是粉尾暗口袋內的碎片「塞子」,清掉口袋變大 → 排除。
- c2(= rig_v70):清 8 島 209px。speck ΔE 3c **24.8→0.2**、3a 7.3→背景、3b 8.2→0;AC3p 同 REF;AC5t_r 不變;setup 0px。
- AC14u hair_under Swish 4734→4911:**閉運算重分類**(島從「其他件聯集」消失 → close15 輪廓縮,原本就可見的 hair_under 被改判外漏)。AC-fp(多 src 聯集)4 動畫 + Swish 4× 密:a_out 0、u_new_out 0 ✅;正對照 tails 侵蝕 a_out 37613 旗標。→ 依 chunk414 規則裁決非回歸。

## 教訓
- 「底墊」件(z 最底)的島 flo 恆 = exp(底下沒東西);要用目視/口袋位置分「背景上的碎屑」vs「件內暗口袋的塞子」。
- `s4_footprint_delta.py --src` 現在吃逗號多件(足跡聯集),多件同時移除時用。

## chunk417 (i9b):v70 重掃 + 剩餘兩島
- v70 census 76 島 / 27 件;dyn 只有 18 島曾曝光。**hair_under3d–n 共 ~55 島在 4 動畫 exp = 0**(全程被前件蓋)→ 不必處理(本來 STATE 列為待目視)。
- **hair_under#1**(42px,bbox (50,301) 6×8,髮尾旁暗紫塊):4 動畫皆曝光 652 px·幀、flo = exp(浮在背景上)→ 清 α。dyn dE(Swish)9.7→1.7;`s4_speck_contrast --src hair_under` speck 8.9→6.6(Swish)、10.0→7.5(HT)。AC3p Swish 438→442(f01 新 4px 點 (42,311) 在足跡內)。
- **hair_under3b#1**(82px,粉尾暗口袋塞子;chunk416 判定不能清):新 `shade` 模式 RGB ×0.4、α 不動 → dE 25.6→**4.8**。比例掃描 0.45→7.9、0.6→4.8、0.75→8.3(U 形:壓太暗變成比口袋邊更暗的洞)。
- AC-fp(`--src hair_under,hair_under3b`)4 動畫 a_out 0、u_new_out 0。
- 教訓:**塞子型島用「壓暗到外環亮度」而不是清 α**;最佳比例要掃,不是越暗越好。
