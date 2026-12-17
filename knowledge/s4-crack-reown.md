# S4 — V/H 細縫線稿重歸屬(crack re-ownership)(chunk 428,(i2d2))

## 發現
chunk427 留下的 AC5h 逐件旗標(hair_front_left / hair_front_right / skirt)**不是剪影問題,是細縫**:
後件 α 在前件輪廓外 1–4px 有一條 **α=0 縫**,把本件 V 與 H 切開(`audit_428/crack_skirt_v76.png`、`crack_hfr_v76.png`:黑帶 = 非本件非 front)。
- setup 下縫由**更後面的件**透出(skirt 縫 → tails_mass / hair_main / pocket_under;hfl 縫 → hair_main),顏色 = 原圖前件線稿(skirt 縫 src RGB ≈ (27,21,46))。
- 縫在 front(α≥250)外 → chunk427 的 front 內膨脹(`s4_shape_ghost_fix`)碰不到,所以「膨脹反升」。
- 真渲染(magenta 底)看得到:v76 這些邊界是一條**透底細線**(`audit_428/seam_close_v76_vs_v77_crops.png` 左欄紫線)。

## 修法 `tools/mesh_gen/s4_crack_reown_fix.py`
G = close(α, r) \ α ∩ dilate(E∩par, 6) ∩ setup 合成 α≥250(只填內部縫,不碰角色外輪廓)。
- **owner**:G 內每像素最近、繪製順序在本件之後的件 q(α≥128 距離 ≤3):q α=255、RGB = **畫到 q 為止**的合成色 → q 之後各件照常疊,setup 合成不變;線稿跟著前件 q 走(美術上正確)。
- **本件**:α=255、RGB = TELEA 本件色(setup 被 q 全蓋;動畫曝光時是本件連續色)。
- `s4_setup_composite_diff` **0px**(max .49)。`--seed-front` = 不限 AC5h 旗標,全 front 邊縫(r3/r4 實驗)。

## 結果(quick 四動畫 + AC5g/r/h;`audit_428/`)
| 版 | 內容 | 內部透底 px Σ(四動畫,vs v76) | AC5h 旗標 / pool | 其他 | setup |
|---|---|---|---|---|---|
| v76 | — | 588,597 | hfl/hfr/skirt;.568/.628 | — | — |
| c1 | 3 件 r2 | — | hfr;.580/.660 | AC5t_r Idle .098→.104 | 0px |
| **c2 = v77** | c1 + hfr r4 | **−1.0%(−6.1k px)、0 幀變差** | **無**;.578/.666 | AC5g/AC5r ✅ | **0px** |
| c3 | 全 18 件 `--seed-front` | −8.1% | sleeve_left、tails_mass ❌ | **AC5g ❌**(boot_right .238>.108) | 4px |
| c4 | c2 + 6 件 seed-front(排除 boot/tails/sleeve) | −2.7% | 無 | AC5t_r Idle .111(邊際 .007) | 4px |

曝光 Γ 平行剪影像素(3 旗標件 par):200 → 126(−37%)。

## 教訓
1. **旗標件先目視拓樸再修**:AC5h 對「縫的一側邊」也會響應(縫邊平行 Γ),修法完全不同(重歸屬 vs 膨脹)。
2. **修後件變「不可判」不是通過**:縫邊本身是 null(V 剪影 ∩ 平移 front)的主要來源,縫填掉後 n_null 11→3、20→3 → AC5h 變 judged=False。
   比較要看固定量:par px、內部透底 px;旗標清零只能當輔助。
3. **全件重歸屬會傷紋理閘**:boot_right 取得 sash_train 線稿 472px、本件 TELEA 523px → AC5g 方向場 ❌;大面積 TELEA 要限在細縫(r≤2)且避開 AC5g 可判件。
4. setup 0px 需要「畫到 q 為止」的合成色,不是最終合成色(q 之後還有半透明件)。sequential 多件處理時 owner 也是後續件的 pid → c3/c4 出現 4px 漂移(max 5),未追。

## 副產發現:渲染透底縫主要來自 runtime(下一步 (i6) 的依據)
`tools/mesh_gen/s4_seethru_count.py`(α<200 且不連外部背景的像素)量 v76 真渲染:Idle f00 **4,956 px / 628 塊**,其中 2 塊大洞(1,654 px = 髮與尾之間、兩靴之間的**合法背景**)、
其餘 **~3,300 px 是沿件邊界的細縫**(`audit_428/render_seams_v76_idle_f00.png`)。
同一份 layers 的 python setup 合成(`s4_setup_composite_diff` 的 α-over)內部 α<200 只有那 2 塊合法背景、**細縫 0** →
細縫不在 setup 靜態合成,而是動起來才出現:候選原因 (a) 後件 α 恰止於前件 Γ、底墊(underlap)不足,件相對移動 ≥1px 就開縫;(b) atlas 雙線性取樣 / 半透明邊互疊。(mesh 是 α>0 膨脹 1px 的格網,`s4_rig_build_v2.py:71`,**不是** hull 裁切。)未驗證哪個為主 —— 下一步先用 setup pose 真渲染(無動畫)量細縫,區分 (a)/(b)。本 chunk 的重歸屬只修到其中 ~1%(後件 V/H 間 α=0、setup 由更後件墊住的那種)。

## 全閘結果與未決(chunk428 收尾)
- v77a(3 件 r2 + hfr r4)全閘:AC1m ✅,但 **All/AC5w 12→41、AC5w_p40 34→438、AC5p_knn 439→615**(tails_mass @241,337,19×38)。
  tails H 在該處本就有暗紫塗抹(v76 起);skirt 縫上的 tails 暗色 V 像素原本當 AC5w ring 參照 → 重歸屬後參照消失,既有缺陷被看見。
- `--clean-behind`(後件縫上線稿色改 TELEA)不改善 AC5w,且 earrings/choker 被改色 → AC12g 碎塊 5px ❌ → 棄用。
- hfr close r4 棄用:那是髮束間露耳環的合法空隙(owner=head 會吃 114px 耳環色)。
- **教訓 5**:修縫會移除其他閘的「局部參照」—— 改歸屬前先查哪些件的 V 會因此變 H,並對那些件跑 AC5w/AC5p。
- **教訓 6**:repo 已有 `s4_setup_gap_fill.py`(setup 件間縫 close k5、--geo 避免 AC12g 孤島)—— (i6) 先讀它。
