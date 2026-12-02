# S4 rig_v5:第二支動畫 Tail_Swish — rig 泛化驗證 + 三個評估器盲點 (chunk 342, 2026-12-02)

承 `s4-rig-v4-fragments-black.md`。bridge 第三輪仍未回 → 走 STATE_S4 下一步 (2) 的「第二支動畫驗證 rig 泛化」。
結論:**Idle 調出來的 rig 不能直接泛化到大擺幅**;Tail_Swish(尾巴 per-slot p95 ≈ 3.6× Idle)揭露了 1 個 rig 設計缺陷 + 3 個評估器盲點,都已修/校準。

## 新工具 / 改動
| 檔 | 用途 |
|---|---|
| `s4_rig_build_v2.py`(改) | `extra_anims`(第二支以後動畫,以 Idle 參數為底覆寫 + `chain_rot` 覆寫骨鏈幅度/相位);chain 新鍵 `center`(徑向環帶權重)、`swing_side/far_damp/side_ramp`(有號側別,**負結果,勿用**) |
| `s4_rig_eval.py`(改) | `--tails-range lo,hi`、`--face-range lo,hi`(各動畫自己的「有在動」意圖區間);存 `seam_masks.npz`;sheet 取樣幀按幀數比例 |
| `s4_rig_mesh_distort.py` | **AC8 mesh 剪切/翻面閘**(vertex dump 精確頂點):每三角面積比 r 與主伸長比;fold=0、bad_frac≤1%、shear_p99≤1.6 |
| `s4_chain_sweep.py` | 骨鏈參數**離線 LBS 掃描**(不渲染,~0.2 s/組):fold/shear/位移 p95/指定 ROI 最大位移;與渲染結果吻合(r2 fold 24 vs 26、r4 35 vs 35) |
| `s4_rig_seam_carry.py` | **AC3s_c**:AC3s 縫像素經 mesh 反推回 setup 位置 → 若 setup 為可見背景 = 攜帶天然縫,排除;剩餘元件若接觸的 slot 兩兩骨樹距離 > 2 = 非關節部件自然分開,排除 |
| `s4_hidden_gap_fill.py` | **AC9 隱藏內洞**:部件貼圖內透明洞(close15)被「畫在前面」的 slot 蓋住者 → TELEA 補實(mask 含全部 alpha<128,承 AC7 教訓) |
| `rig_v5/run.sh` | `<tag> <runtime> [work] [anim] [frames]`;`EVAL_ARGS` 傳 eval 參數;全 slot vertex dump → AC3s_c → AC6 → AC8 |

## 診斷鏈(每一步都用量測否定/確認,不靠猜)
1. **r1 縫 1561px 在雙腿間 (308,779)**。假說「tails_mass 夾在腿間那條被甩開」→ 加有號側別 r2 → **縫完全不變** → 否定。
   消融 `tails_r` 回 Idle 幅度 → 1561→112:真因是 **rest_tails_r**(rest 平板層,無隱藏補圖)−3° 擺開腿間。**rest 層擺幅不可超過 Idle**。
2. 剩餘目視:**尾巴毛中出現黑洞**。貼圖該處 alpha 全實 → 不是貼圖洞,是 mesh 剪切:兩尾間透明凹口被拉進毛裡。
   AC3s 看不到(扣 slot 自身閉運算為天然縫);像素版 self-gap(close9)也看不到(凹口通外側)→ 寫 AC8(幾何)。
   校準:Idle(目視乾淨多輪)shear 1.41、fold 0;Swish r2 fold 26、r −5…7、shear 28 → 門檻 1.6(不是 1.35)。
3. **rig 設計缺陷**:line 模式 tl_tip 帶是 y 261–898 的**垂直條**,pivot 在 (55,700) → 頂端力臂 455px vs 鄰帶 340px → 剪切翻面。
   徑向環帶(r3)反而 Idle 也翻面 8 → 原因是側別硬切在徑向下 s 不連續;平滑 ramp(r4)仍翻 → 側別遮罩本身就是翻面源(而它是為錯誤假說加的)。
4. 離線掃描 27+13+32 組:**徑向 + 無側別 → fold 0、shear 1.16–1.5**;但中心在尾根 (215,520) 時腿旁尾巴位移 100px → 與腿開縫 448px。
   **中心/pivot 下移到 (215,800)**(尾巴與腿交會處):腿旁 ROI 位移 4.4px、尾尖 p95 115px、shear 1.48 → r6。
5. r6 剩縫:f21 袖旁 = 追蹤到貼圖 (22–32,438–451) = **兩尾間的外輪廓凹口**整塊滑到靜止袖子旁被包住 → 合法分離,AC3s 誤判;
   f5 左上 = 尾尖從髮梢下擺出(head 系 vs hip 系,非關節)→ 合法分離。→ 寫 AC3s_c。
   校準:r1(真縫 rest_tails_r↔腿,兄弟骨)仍 1560 ❌;x_tr 112→3;r7 265→17;Idle 13→8。
6. AC9 對 tails_mass 補實 69px(覆蓋前件下的內洞),對縫無影響(f21 洞不是這類)——但仍是真缺陷,保留修正。

## 輪次
| 輪 | 改動 | Idle AC3s/AC4/AC8 | Swish AC3s | AC3s_c | AC8 tails fold/shear | face | 判定 |
|---|---|---|---|---|---|---|---|
| r1 | 第二支動畫(rot 3/5.5/8,tails_r −3) | 9/3 ✅ ✅ (不變性 = rig_v4) | 1561/993 | — | 26 / 28 | 4.07 | 腿間大縫 |
| r2 | 有號側別(硬) | — | 1560/993 | — | 26 / 28 | 4.07 | 假說否定 |
| x_tr | 消融 tails_r → Idle 幅 | — | 112/112 | 3/2 | 26 / 28 | 4.07 | 真因 rest_tails_r |
| r3 | 徑向環帶 + 近共點 pivot | 17/16, AC4 ❌, fold 8 | 309/246 | — | 27 / 8 | 4.07 | 側別不連續 |
| r4 / r4b | 平滑 side_ramp(徑向 / 線) | fold 0 / 0 | 149 / 112 | — | 35 / 32 | 4.07 | 側別=翻面源 |
| r5 / r5b | 徑向無側別;Idle 幅縮 | 9/3 ✅ ✅ shear 1.06 | 448/207 | — | 0 / 1.48 ✅ | 4.07 | 腿旁開縫 |
| r6 | 中心/pivot 下移 (215,800) | 13/10 ✅ ✅ | 231/176 | — | 0 / 1.48 ✅ | 4.06 | 剩合法分離 |
| r7 | AC9 tails 內洞補實 69px | 同 | 265/210 | **17/17 ✅** | 0 / 1.48 ✅ | 4.06 | — |
| **r8** | Swish chest 0.5 / neck 0.4 | 13/10 ✅ ✅ ✅ | 148/124 | **17/17 ✅** | **0 / 1.48 ✅** | **3.60 ✅** | **採用** |

r8 Tail_Swish:AC1 ✅(0.57/IoU 1.0 同前)、AC2 loop 0、AC3s_c ✅、AC4 ✅(tails per-slot 52.7 ∈ [29.3,73]、face 3.60)、AC7 0、AC8 ✅、AC9 0。
r8 Idle:全過(AC3s 13/10、AC4 tails 12.4、AC6 sash/sleeve ✅、AC8 tails shear 1.06 — 比 rig_v4 的 1.41 好)。

## 未解 / 限制
- **AC5(紋理)**:Swish 中段左上尾尖擺出時,露出髮下底墊的 TELEA 橫向拉絲(目視淡色條帶)。客觀閘看不到 → 需 patch-based 補或 bridge 單條尾巴。
- **AC6 不適用徑向扇形**:cloth_metric 以 x/y 軸切根/末梢,徑向尾巴 lag 讀 0.0/負值無意義 → 需改「沿 s(環帶)分根/末梢」版本。Swish 中 sash AC6 lag 讀 0.0(Idle 0.125)也待查。
- **AC3s_c detach 規則**:只接觸單一 slot 的小元件(≤9px)一併排除;bone-tree 距離 ≤2 視為關節是啟發式,換角色要重校。
- stiffness_ex Swish 0.29(Idle 0.12)— 非閘,曲線手感留使用者。
- 腿間 rest_tails_r 只能 Idle 幅;若要更大擺幅需把 rest 尾巴拆件或補隱藏區。
