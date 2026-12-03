# S4 rig_v9:第四支動畫 Arm_Sway + AC10 幽靈複本閘(ghost/duplicate)+ rest 去重 (chunk 346, 2026-12-03)

承 `s4-rig-v8-headtilt-ac6v2.md`。bridge 第三輪仍未回。

## 1. Arm_Sway 審計抓到的兩類問題(既有閘全沒抓到)
a1(arm_l 6°/hand_l 8°、arm_r −5°/hand_r −7°):AC3s_c 只有 23(✅),但目視:
- **吊牌 tag_pendant 出現兩份**:rest 底墊(切件時沒挖掉的原圖)裡有吊牌原圖;吊牌所在 x>338 被 split 到 `rest_sleeve_r`(綁 arm_r)→ 手臂一動底墊的吊牌跟著跑出來。
- **右手鬼影 + y=520 水平直切**:右袖/右手跨 `rest_sleeve_r`(y≤520)與 `rest_tails_r`(y>512)兩層;右袖本就沒切件(chunk288 使用者裁示放棄)→ 大動作必破。
→ 決策(L3):Arm_Sway 大動作只給**左臂**(sleeve_left 有 mesh、hand_left 有切件),右臂維持 Idle 幅(±1.5°/2°)。要右臂大動作需先切右袖(可列 bridge 任務)。

## 2. AC10 幽靈閘(`s4_ghost_mark.py` + `s4_ghost_count.py` + `rig_v9/ghost.sh`)
- 幽靈 = 底層件 B 的像素被前件蓋住(α≥128)且 box5 平均 |B−front| < 10(同位置複本)∧ 深入前件 > band ∧ 與 B 自身可見像素局部均色 ΔE > foreign(同材質複本 = 無害底墊)。
- **marker 渲染**:幽靈像素塗洋紅 → 同 cfg build+render → 數每幀可見洋紅(連通塊 ≥4px)。**真 setup.png 為負對照 = 0**(4 動畫全部 0 ✅;注意 f00 ≠ setup,f00 是動畫 t=0)。
- 校準(目視為真):
  | 參數 | 結果 |
  |---|---|
  | foreign 0 | 靴/腿同色皮革複本大量計入(目視無害)|
  | foreign 25 | 留下手指/指甲、吊牌、髮在尾上 |
  | band 6 | **漏抓指甲雙影**(手指 < 12px 寬,整根都在 band 內)→ 去重後指甲仍雙 |
  | **band 2** | a2 正對照 max 1265(吊牌 364px 塊、靴);去重後指甲雙影消失 ✅ |
- **AC10 門檻(≤20px/幀)目前沒有任何版本過**:剩餘主要是 boot_right/leg_right/tails_mass 層裡「腿/髮」的複本,目視為延續性材質(無害)→ 閘仍偏嚴,屬**觀測指標**,不擋版。下一步:按「件內 vs 跨件」或局部結構(邊緣/特徵點)再細分。

## 3. rest 去重(`s4_ghost_mark.py --dedup __rest__`)
inpaint 遮罩 = 全部複本像素(含 band,避免 TELEA 從複本邊吸色);只寫回深區幽靈。只動「被前件 α≥128 蓋住」的像素 → setup 位元相同(0 px 差、cd 0.59)。
| 版本 | Idle max | Swish max | Head_Tilt max | Arm_Sway max(可見幽靈 px, band2/foreign25)|
|---|---|---|---|---|
| rig_v8 | 1155 | 1274 | 1162 | —(無此動畫)|
| rig_v9 | **789** | **1075** | **773** | 807(a2 去重前 1265)|
其餘閘(AC1–AC9r)三支舊動畫位元相同。

## 4. Arm_Sway final(a5)
AC1/2/3b/3s/4(face-range 0.5,6)✅、AC3s_c 2、AC6v2 sleeve(lag 0.069、比 1.54)✅、AC8 sleeve shear 1.37 ✅(a1 鏈 [6,8] 為 1.69 ❌ / r_min 0.57)、AC9r 286 ✅。

## 教訓
1. **「沒挖掉的底墊原圖」是第五類瑕疵**(縫/洞/紋理/黑斑之外):內容正確 → 紋理閘、縫閘都抓不到,只能追「像素來源」→ marker 渲染是通用的來源追蹤法。
2. band(刻意底墊寬)必須小於最細特徵寬(手指、吊牌邊);接縫底墊適合直切大邊,不適合細件。
3. 未切件區域(右袖)= 動作上限;新動畫要先查「該骨帶的 rest 區塊是否跨層」。
