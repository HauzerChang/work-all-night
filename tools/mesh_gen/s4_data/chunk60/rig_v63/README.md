# rig_v63(chunk407)— (h2) AC5t_r flag tile 補料 HF 重注入

綁定 / 曲線 / 時窗 = rig_v62;layers = v62 + tails_mass 補料像素重注入 5068px(只 setup 被蓋像素;setup 合成逐位元同)。重現:`bash rig_v63/build.sh`(逐位元同,~2 分)。

## 方法
1. `quick_ac5t.sh`:v62 四動畫 exp.npz + AC5t_r(~1 分)。
2. `s4_flagfill_mask.py`:四動畫 flag tile 聯集、tile 補料佔比 ≥0.25 → 只取補料像素(max_c|layer−原圖|>20 ∩ setup 被蓋)。
3. `s4_hf_inject.py --grow 0 --split 16 --ef-hi 1.2`(新旗標 `--ef-hi`:來源能量比上限罰):保補料 LP 色、同件 V 搬 HF。
4. `s4_hidden_merge --opaque 250`。
5. r5:r2 的 16px 拼貼讓 AC5o ❌(新 low tile 9、群 5 > 限 4)→ 這 9 tile 外擴 6px 還原 v62。

## 輪次
| 輪 | 內容 | AC5t_r Idle/HT/Arm/Swish | 其他 |
|---|---|---|---|
| v62 | — | 0.118/0.103/0.092/0.066 | AC5o grp 3 |
| r1 | Idle flag、佔比≥0.5 | 0.105/0.086/0.074/— | |
| r2 | 四動畫、≥0.25、ef_hi 1.2 | 0.105/0.084/0.071/0.056 | **全閘:AC5o ❌**(rate 0.085、grp 5>4)→ `ac5o_r2_REJECTED.json` |
| r3 | r2 + σ4 | **0.125 ❌**/0.096/0.082/0.062 | 搬更多 HF → crack 增 |
| r4 | r2 + ef_hi 0.9 | 0.107/0.085/0.072/0.056 | streak 7→23 |
| **r5 = final** | r2 − AC5o 新 low tile 還原 | **0.107/0.088/0.075/0.058** | **374 共同項 0 回歸**;AC5o grp 3;AC5p 最大平塊 345→170;AC5w 12/12;AC12v_wide 0;AC1m/AC1m_r ✅;AC3d worst_inc 0 |

目標 Idle ≤0.09 **未達**:剩 119 flag 中 ~47 tile 幾乎全是原圖天然粉毛(補料佔比 <0.25,不可動);見 `knowledge/s4-ac5t-hf-reinject.md`。
目視:`cmp_idle_f06_v62_v63.png`(左 v62、右 v63)。

## 重現全閘
`rig_v62/all4.sh final <rt> /tmp/w62 /tmp/none`(事後 `git checkout -- rig_v62/eval`,~11 分)→ `rig_v63/all4.sh final <rt> /tmp/w63 /tmp/w62`(~40 分,背景 timeout ≥1h)→ `rig_v62/ac1m.sh` → `rig_v63/ac1m.sh … /tmp/w62/final` → cp ac1m.json → `s4_gate_table.py rig_v62/eval/final rig_v63/eval/final`。
