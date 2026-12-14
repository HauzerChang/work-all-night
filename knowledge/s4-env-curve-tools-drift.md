# S4 環境漂移:curve_tools 路徑搬家 → 建檔靜默退化(chunk 415)

## 症狀
新容器跑 `rig_v68/quick_ac5t.sh` 重現 v68 基線:AC5t_r Idle **0.115**(已提交 0.093)、HT AC3p core 133(148)、Swish AC14u 4618(4734)。

## 排查(逐項排除)
| 假設 | 測法 | 結果 |
|---|---|---|
| OpenCV 5.1 / numpy 2.5 升版 | venv 換 opencv 4.12 + numpy 2.2.6 重跑 Idle | jiuwei.json 位元同、14 幀 0 差 → 排除 |
| spine-webgl.js 3.8 branch 改版 | 改用 repo 內 `.claude/skills/spine-asset-request/.../spine-webgl-3.8.js` | AC5t_r 同 0.115 → 排除 |
| 渲染 | 跟已提交 `rig_v68/eval/final/Idle/sheet.png` 逐幀比 | f00–f01 相同、後面幀不同 → **動畫(建檔)不同** |
| 建檔依賴 | `s4_rig_build_v2.py` 讀 `/root/.claude/skills/synced/*/spine-ai-editor/assets/curve_tools.py` | **路徑已不存在**(skill 改成同步到 `/root/.claude/plugins/synced/*/{spine-ai-editor,lula}/skills/spine-ai-editor/assets/`)→ `ct=None` 靜默退化 |

## 修正
- `s4_rig_build_v2.py`:多路徑 glob 搜 `curve_tools.py`;**找不到就 SystemExit**(`S4_ALLOW_NO_CT=1` 才放行)。
- `s4_rig_motion_metric.py`:同樣補 plugins 路徑。
- 修後 v68 quick 基線**完全重現**:AC5t_r .093/.077/.064/.045、HT AC3p 148、Swish AC3p 438、Swish AC14u 4734。

## 教訓
- 「可選依賴 try/except → None」在評估管線裡等於**靜默換基線**:之後所有 REF 對照仍「自洽」(兩邊都退化),但跟已提交的 eval 不可比。外部依賴缺失要 fail loud。
- 每個 session 開頭先用 quick 重現上一版已提交的 AC5t_r(四個數)當環境健檢,1 分鐘。
