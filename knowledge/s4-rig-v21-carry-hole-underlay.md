# S4 rig_v21:AC9c 攜帶缺口閘 + 上層凹口底墊件(chunk 358, 2026-12-05)

承 `s4-rig-v20-box-crop-reassign.md` §3(改歸造成「跟著擺的洞」,既有閘全盲)。

## 1. AC9c 閘設計(`s4_carry_hole.py`)
- 改歸挖掉的是**開口凹槽**,不是封閉孔 → AC9r(封閉、不連外部)看不到;要用 close(15×15) 才看得到。
- per-slot 絕對量(凹口外露 vs setup)對大件無鑑別力:tails_mass 天然凹口 setup 2248,r3 的 744px 洞被淹沒。→ 只當報告。
- **回歸模式**:候選合成透底 close 孔 − 參考 rig 同幀孔(膨脹 2px),再 ∧「某件自身 close 凹口」(排除兩件分開的天然縫),最大新塊 ≤ 80。
  正對照 v20 r3 → 178(未加自身凹口條件 546,但也會誤抓 v20 尾尖 296);負對照 final vs final/r3 → 0。
- 參考 rig 一律用**上一版已接受**的 final(閘是回歸閘,不是絕對品質)。

## 2. 上層件被搬走像素 → 底墊要另立件,放下層件之下
- v20 r1 尾尖從 hair_main(上)搬到 tails_mass(下):setup 時凹口由尾尖填,尾巴擺走 → 透底(AC9c vs v19:Idle 100)。
  v20 knowledge 說「上層不需補」只在原圖該處後面就是背景時成立;本例凹口嵌在髮內暗底中,透底會變成髮中白洞。
- 不能 inpaint 上層本身(setup 會蓋掉尾尖)→ `s4_underlay.py` 產 `hair_under`,builder cfg `underlay` 插在 tails_mass 之下、綁 hair_main 骨。
- 三輪教訓:實心+環 → setup 漏 157 px(環落在 setup 透明處;**底墊只能放在 setup 已被完全蓋住處**);
  限縮後 setup 0 差但成「留在原地的暗粉殘影」(底墊形狀 = 搬走的尾尖輪廓,v19 粉塊問題的弱化版);
  → `--no-pink`(Telea 源排除粉)+ `--feather 10`(α 依距上層不透明區淡出)= 像髮後暗底延伸,無殘影。feather 讓 AC9c vs v19 回到 ~92(α<128 仍計孔),vs v20 ≤ 49 ✅;目視判優。
- 新增件會改變其他閘的部件關係:AC3s_c detach 規則(非關節相鄰才排除)因 hair_under 與 hair_main 同骨而誤留天然分離縫 → `*_under` 別名到同骨本體件。**加輔助件時要檢查所有用 slot 集合/骨距的閘**。

## 3. 結果(v20 → v21,四動畫 run.sh 全閘)
AC1/AC3s_c/AC8/AC9r/AC5h/AC5h_hr/AC10f/AC11v/AC12d/AC13f 四動畫皆與 v20 同值;AC11c n_fail 13/13/15/14 同;AC9c(ref=v20)4/49/4/5 全 ✅;setup 合成與 v20 最大差 1。

## 4. 未解
- AC9c 絕對模式:Tail_Swish sleeve_left 凹口外露 569(左袖後縱縫透底,= AC11c sleeve_left|tails_mass 83 的同一處)。
