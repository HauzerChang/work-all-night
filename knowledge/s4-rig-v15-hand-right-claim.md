# S4 rig_v15 — 前件漏切末梢認領 + region rest 層曝光補圖(chunk 352)

## AC12d 全件普查(chunk351 下一步)
四動畫 × 全 slot 跑 `s4_dark_carry.py`。各件自身暗色比例(Y<70∧chroma<28 / α≥200):
| 淺色(適用) | head 4.0%、tag_pendant 1.3%、sleeve_left 4.2%、hand_right 6.6%、hand_left 10.6%、fox_ears 11.6% |
|---|---|
| 暗色(不適用) | boot 97%、belt 85%、earrings 82%、sash_train 63%、hair_* 36–50%、choker 40%、leg 30%、skirt 26%、tails 24% |
- STATE 原以為「淺色前件 = sash/skirt/tag/boot」→ 錯:sash/boot/skirt 是暗件;但它們 AC12d 也都 ≤21(過)。
- fail 項分類:hair_main/hair_front_right(Head_Tilt 148)= 內部髮絲暗紋隨頭移動(本色,誤報);fox_ears 70 = 耳外輪廓線(本色);
  rest_* = 背景層,手移開露出暗袍是**正確**的 → AC12d **不適用 rest_***;hand_right 55 = 指縫透出背景(真)。
- 規則:AC12d 只對「暗色比例 <12% 的前件」有意義;內部暗紋需另用「觸外緣」限制(halo 選法)才不誤報。

## 漏切末梢(幽靈指尖)
- 現象:SAM 切 hand_right 太緊,指尖(122 px)留在 rest;手一動,指尖留原地。AC10t(marker 追「前件複本」)抓不到 —— 它們不是複本,是**唯一一份**。
- 色彩 Mahalanobis(手色)分類失敗:手色 ≈ 淡毛色,誤抓 2540 px。**GrabCut(原圖,手層當 FGD 種子)** 精準:far 10/14/18 → 101/101/121 px。
- AC10f 門檻用「原圖平移 6px」機率中位數(背景色剛好近指尖色的基準):v14 97–107 / chance ~56 → fail;v15 27–30 / chance ~48 → pass(四動畫)。

## region rest 層的曝光補圖
- `s4_exposed_hidden.py --setup-slots`:region = 4 角 2 三角(uv 0,1/0,0/1,0/1,1 = 左下/左上/右上/右下),setup 角由 attachment x/y/w/h + 骨世界座標。
- rest_* 不在 manifest → `s4_rest_part.py` 臨時件(rest_fg × setup α)→ zone_gate / patch_fill → `s4_rest_merge.py` 只寫差異像素回 rest_fg。

## 輪次教訓
| 輪 | 做法 | 結果 |
|---|---|---|
| r1 | patch src_box 340–455 | 抄到吊牌紅/亮點 → 手右側紅白鋸齒條(更糟) |
| r2b/c | 認領 + src_box 392–458;EM 0 vs EM 3 | EM 0 鋸齒/暗塊;**EM 3 平順** |
| r3 | halo_transfer 預設(觸外緣) | 選到手外輪廓線 282 px(v14 已證不可動)→ 改 `--interior`(不觸外緣、面積 ≥15)+ ROI 只取真指縫(下段是小指內側輪廓線) |
| r4 | 去 ring(保 setup) | setup 10 px,但指尖外緣殘點留著 |
| r3/r4 | 指縫轉透明 | 露出 rest **α=0 細縫 → 純黑洞**(曝光圖只補「原本會被看到」的部分;開孔改變了可見性)→ r5 `s4_rest_slit_fill.py` |
| r5b | ring 2 + slit fill | **final**:四動畫 AC5h_hr/AC12d hand_right/AC10f 全過,其他閘同 v14;setup 206 px |

通則:**前件開孔(轉透明)= 改變後層可見性** → 必須重算/補後層 α;前件邊界改變(認領)後要重跑曝光圖再補。
