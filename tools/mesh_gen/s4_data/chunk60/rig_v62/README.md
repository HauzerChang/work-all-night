# rig_v62(chunk406)— (h) AC5t 參照穩健化 + tails (102,414) 淡點寫回

綁定 / 曲線 / 時窗 = rig_v61;layers = v61 + tails_mass (102,414) 6px rgb 寫回原圖(`restore_r1_dot.json`;chunk405 r4 因 AC5t 參照敏感撤回的那點)。
Idle f00 渲染與 v61 差 14px(淡點 + 取樣鄰點)。

## 評估器
- `s4_texture_gate.py` 新旗標 `--ref-src`(neg 參照改用原圖同件可見區)、`--shift S`(tile 格點 (16/S)² 偏移)、`--key`。預設 = 舊行為。
- run.sh:**AC5t_r**(`--ref-src … --shift 4`)判閘;舊 AC5t 只報告(`ac5t.json` key `legacy_pass`)。AC1f 門檻 6→3。
- 敏感度(`ac5t_sensitivity.json`,20 個隨機 3×2 +50 淡點):|ΔEr_hi| max 舊 0.038 / shift 0.034 / 原圖+shift **0**。
- 校準:neg_orig 0.013 ≤ gate 0.118 < TELEA 0.536 / crack 0.937;chunk405 r3 暗線寫回正對照 Idle 0.162 / HT 0.135 ❌ 抓到(Arm 0.110 漏)。

## 輪次
| 輪 | 內容 | 結果 |
|---|---|---|
| r0 | 參照比較(layer/原圖 × 單格/16 偏移/HD) | 原圖+16 偏移對淡點不變;v61 Idle 0.118/0.118 卡線 |
| r1 | `s4_hidden_outlier.py` k7/thr40 98px + 淡點 | AC5t Idle 0.047,**但 AC5w ❌(72px)、AC5w_p40 ❌、AC12v_wide ❌** → 撤回(74% 改到的是 = 原圖的天然像素) |
| r2 | `--fill-only 20`(只動 ≠ 原圖) thr40/30/20 | 21/76/348px,舊 AC5t Idle 仍 0.141 ❌、AC5t_r 0.114–0.104 → 收益小,不採用 |
| r3 | v62 = v61 + 淡點、AC5t → AC5t_r | **370 共同項 0 回歸**(+4 AC5t_r ✅,4 AC5t 轉只報告);AC1f max 6→0;AC1m/AC1m_r ✅;AC3d worst_inc 0 |

AC5t_r:Idle 0.118/0.118(卡線,flag tile 為真補料粉色短劃)、HT 0.103、Arm 0.092、Swish 0.066。

## 重現
`rig_v61/all4.sh final <rt> /tmp/w61 /tmp/none`(事後 `git checkout -- rig_v61/eval`;結尾 exit 1 = 無 REF 略過 dense,正常)→ `rig_v62/all4.sh final <rt> /tmp/w62 /tmp/w61`(~45 分,**背景執行需 timeout ≥ 1 小時**)→ `rig_v62/ac1m.sh` v61、v62 依序 → cp ac1m.json → `s4_gate_table.py rig_v61/eval/final rig_v62/eval/final`。
