# S4:no_under setup 錯色塊還原(chunk404,rig_v60)

## 問題
AC1b(`s4_setup_blob.py`)把 setup 錯色塊分 wrong_top(上層補料蓋住下層,可清)與 **no_under**(下面沒件,只報告)。
v59 剩 3 塊 no_under(thr30/min20;thr40/min40 剩前 2 塊),全是**最上層件自己的 setup 可見像素被改掉**:

| 塊 | 件 | 成因 | 原圖 vs 渲染 L |
|---|---|---|---|
| (218,389) 12×25 | sleeve_left | 外緣 2–4px 暗縫被提亮(chunk378/v39 AC12d「擺動前件暗溝色會被袖帶走」→ 刻意改淺) | ~20 vs ~75 |
| (205,441) 13×23 | pocket_under | 底墊整塊填內襯色,把 setup 可見的暗折線也蓋掉 | ~20 vs ~60 |
| (99,421) 9×4 | tails_mass | 楔尖小補料 | ~45 vs ~160 |

setup 可見 = 該件在原圖這裡就是這個內容 → 理論上直接寫回原圖 RGB 即可。

## 修法(`tools/mesh_gen/s4_setup_restore.py`)
- 像素集 = 塊 bbox±2、該件為 setup 最上層、件 α==255、max_c|src−render| > 20。layer 座標 = 畫面 − offset(setup 渲染與 layer 逐位元同,已驗)。
- **rgb 模式**(預設):只改 RGB → α/mesh/uv 不變。用在**靜止件**(pocket_under 綁 hip 最底層)與小塊(tails)。
- **under 模式**(`--under sleeve_left=skirt`):**擺動前件**不能改回暗色 —— r2 實測 AC12d sleeve_left 26→**58 ❌**(門檻 40;正是 v39 教訓:
  暗縫跟著袖擺開成暗條)。改成「前件剪掉(α→0)+ 原圖暗縫像素移到其下、跟原圖語意一致的件(skirt,暗縫是裙的折影)」,
  並在剪口內側墊 1px(仍被袖蓋 → setup 不變)防次像素切邊露縫。r3:AC12d **26→18**(比 v59 還好:原本被提亮的淺邊也一起剪掉了)。
- mesh 是固定格網(cell 內 dilate α 有像素就保留):剪 86px 邊只讓 sleeve 少 1 個格點;skirt 加 92px 在原 canvas 內、格點不變。

## 教訓
- **no_under ≠ 不可修**:AC1b 的「只報告」原因是「改色會被件帶走」,但那只對**會動的前件**成立;靜止底墊/小塊直接寫回即可,前件則把顏色移到語意上擁有它的下層件。
- 修 setup 錯色要先問「這像素跟哪根骨走才對」(暗縫/折影屬於被投影的面,不屬於投影者)。

## 驗收
AC1b thr40 2→0、thr30 3→0;setup 只改 3 區(其餘逐位元同);AC12d sleeve 26→18;全閘表與 AC1m 見 `log/s4-2026-12-13-404.md`。
