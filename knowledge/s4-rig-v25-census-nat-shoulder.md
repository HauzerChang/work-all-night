# S4 rig_v25(chunk362):census 天然直輪廓排除 + 肩頸框裁改歸

## 1. AC11c 誤判:直的天然輪廓
- census 預設 `--mode straight` 只看「邊沿切線方向連續 ≥15px」= 直線。靴子外緣、手指側緣在原圖本來就是直的 → 被當硬切(v24 boot_right|rest_tails_r 37px、hand_left x=177 20px…)。
- `--mode color`(setup 內 1px vs 外 2px RGB<40)對暗靴 vs 暗底無鑑別力。
- **判別特徵**(原圖、每段 8 連通連續邊):內 1–2px vs 外 2–3px 的 Lab ΔE 中位數 + L 階符號一致度 |mean(sign(L_out−L_in))|。
  天然輪廓:ΔE 17–24、符號 1.00(一側恆暗);真切:符號 ≤0.89 或 ΔE ≤6.4(穿過同材質紋理,明暗正負交錯)。
- `--nat --nat-de 15 --nat-sign 0.95 --nat-minlen 6`:正 12/負 4 全對;穩定窗 de 15–17 × sign 0.9–1.0。**de≤12 會吃掉 rest_sleeve_r / head|hfl 真切段** —— 不要再往下調。
- 教訓:改閘前先「目視標註 → 量特徵 → 掃門檻窗」,標註圖存檔(`rig_v25/eval/census_nat_labels_*.png`)。

## 2. rest 裡的框裁遺留塊(`s4_rest_to_layer.py`)
- rest(未入 SAM 層的剩餘)也會吃到鄰件一角:sash 右側薰衣草布片在 rest_tails_r → sash 擺動時布片被切開。
- 搬進層(RGB=原圖、L≥15 排除暗靴、需與層 8 連通),rest 原處 **Telea 重補 RGB、α 保持**(不開洞,也不留雙份)。順帶補掉 v24 該處 7 個 α≈9–16 針孔。

## 3. 頂層件搬到下層件:夾層隱藏底墊(`s4_color_reassign.py --clear`)
- head(頂層)含左肩圓頂 → Head_Tilt 肩跟頭轉,y=215 橫切 slip 7.6。改歸 sleeve_left(下層)後,**夾在中間的 hair_front_left/choker/hair_main 在 head 下方的隱藏底墊**變成蓋在肩上 → setup 403px 錯(所有動畫閘都沒抓到;只有 setup 對原圖誤差抓到)。
- `--clear a,b,...`:搬入像素處把夾層件 α 清 0。只清「to 之上、from 之下」的件(清 to 之下的 hair_under2 是錯的)。
- ROI 右緣 x=262 會成新縱切(r3 23px)→ 依天然邊界(choker 帶)再補一塊頸下胸口。
- 殘留:肩改靜止後,跟頭動的 choker/hfl 在極端傾角蓋上肩緣 ≈15px 暗點。
