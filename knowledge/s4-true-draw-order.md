# S4 (p3) 真畫序工具 + 歷史「setup 0px」以真渲染重驗(chunk 434,rig_v82)

> 承 `s4-seam-vs-leftover-draworder.md`(chunk433 發現 `s4_crack_reown_fix.order()` 的 −z 序把底墊件畫在最前)。

## 真畫序 = rig json slot 序
`tools/mesh_gen/s4_draw_order.py`:`spine_order(man, spine_json)`、`comp_stack(L, parts, upto, setup_dir, spine_json)`、`setup_visible_ids`、`legacy_order`。
- 真序(由後到前):hair_under2, **rest_tails_r**, hair_under, pocket_under, hair_under3a–n(**setup attachment = null**), tails_mass,
  **rest_torso, rest_head, rest_sleeve_r**, boot_right … hair_front_left, fox_ears, **head**。
- manifest z=0 = {head(最前), 底墊件(最後)} → **−z 序不可用**;chunk433 seam_judge 的臨時修法「z=0 全放最後」把 **head 也放到最後**(本輪修;chunk433 收的孔都遠離 head,裁定不受影響)。
- rest_* 不在 manifest:用真渲染 `fr/slots/setup_<slot>.png`(1:1 圖層座標,460×898)補進合成。

## 驗證器(合成 vs 真渲染 setup.png,α≥250 區 293k px,tol 12)
| 合成方式 | 不符 px |
|---|---|
| 舊 −z 序(manifest only) | 100,875 |
| 真序(manifest only) | 88,159(差額 = rest_* 缺) |
| **真序 + rest_*(setup_<slot>.png)** | **0** |

## 歷史「setup 0px」重驗(真渲染 setup.png 逐版 diff >8)
v75→76 0 · **v76→77 23px** · v77→78 0 · v78→79 0 · v79→80 0 · v80→81 0。
→ chunk428 `s4_crack_reown_fix`(v77)宣稱 setup 0px 是用舊序近似合成量的;真渲染 **skirt 13 + belt 5px 偏離原圖**(dE 0→6–13),
另 5px(head 2、belt 3)是 v76 α<250 透底 → v77 補成不透明(合法修補,保留)。
chunk429–433 的 setup 0px 在真渲染下也成立(雖量法有誤,結論碰巧對:它們的填色像素 setup 都被更前件蓋或填色 = 透出色)。

## 修法(rig_v82)
`audit_434/recolor_true.py`:目標 = 真渲染 v76 vs v81 差 >8 且 v76 α≥250 的像素;依真序找頂層件,**由後到前**改 RGB:
- r3a 用「真序 behind 合成色」→ belt 5px 殘差(且 belt 先於 skirt 處理 → behind 還是舊 skirt 色)。
- r3b 由後到前 + **目標色直接取 REF 真渲染 RGB**(REF α≥250 → 非 PMA 讀回 = 直色;REF 時前件是 AA 半透明疊在後件上,只用 behind 會漏掉前件原本的半透明貢獻)。
- 結果:v82 vs v76 只剩 5px(全是 v76 α<250 的透底修補);這 23px dE vs 原圖 v76 3.7 / v81 9.2 / **v82 3.9**;v81→v82 只改 18px、目標外 0。

## 工具改動
- `s4_pinhole_reown.py` 新 `--spine <json> --setup-dir <fr/slots>` → 真序判可見/頂層 + 真序合成色;**不給 = 舊序(重現 chunk429–433 build.sh,已驗 v81 bit-exact)**。
- `audit_433/seam_judge.py` 新 `--spine/--setup-dir`(rest_* 當透出件,可判 `shows: rest_tails_r` 的孔)。
- `s4_crack_reown_fix.order()` 加警告註解(行為不變,保歷史可重現)。

## 真序普查(v81,`audit_434/pin_census_true.py`)
setup 可見 36 孔/92px(舊序 20/46:含底墊件誤報 7、漏報 hair_main 鏈 / sleeve AC12v 帶 / leg_left)。seam_judge 真序:
hair_main (195–199,315–326) 斜鏈 = **seam**(dB<dF 5–10,保留);hand_right (411,532) 33px 透出 rest_tails_r = ambiguous(舊序因 rest 缺、α<250 根本看不到)。
⚠️ `pinhole_reown --spine` 本身不知 seam 裁定 → 用前先 seam_judge --spine,seam/ambiguous 進 --exclude。

## 教訓
1. 任何「合成近似」都要先對真渲染做 0 誤差驗證(本輪 1 個 CLI 就能做:`python tools/mesh_gen/s4_draw_order.py <layers> <spine.json> --setup-dir fr/slots --setup-png fr/setup.png`)。
2. 「改 α 為 255 的補洞」目標色要取**原外觀**(REF 真渲染),不是 behind 合成:原本前件可能是 AA 半透明。
3. 多件改色要由後到前,否則前件取到的 behind 是舊色。
