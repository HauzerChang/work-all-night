# S4 rig_v28(chunk365):權重場複製錨 copy_from

## 1. 「上層不能被釘」時,反過來讓下層繼承上層權重
- 情境:上層件框裁直切,框外延續內容在下層件;兩件骨相對位移大(頭傾 vs 靜止胸),上層若被釘到下層骨會壓扁(chunk364 r4 AC8 r_min 0.35)。
- 解:builder anchor2 `{"copy_from": 上層slot, "pts": 切邊像素(census --edges-out), "s_scale": s}`:下層頂點靠近切邊處的權重向量 = 上層件在最近切邊點的權重(上層頂點 IDW k=4)。
  Spine 加權頂點位置對權重線性 → 同位置同權重 → 同變形,切邊 slip ≈0;s_scale 內 smoothstep 漸回下層本身骨(扭曲吸收在下層內部)。
- 效果:hfr|rest_torso HT 2.51 → 0.50;rest_torso AC8 r 0.80–1.24。
- **s_scale 要小於到其他切邊/角點的距離**:s20 漏到 14px 外的袖角 (331,218) → rest_sleeve_r|rest_torso 0.61;s12 乾淨。
- 前提:上層件在 cfg chains 中先建;下層必須是 mesh(region 先轉零骨鏈)。

## 2. 窄件夾在兩個不同運動之間 = 綁定極限
- earrings 可見部分是 x 319–325 的 8px 條,左 head 框裁(x=318)、右 hfr 框裁(x=326),兩邊骨不同(head vs hair_fr 自擺 + chest)。
- 試 6 種(copy 先/後套、強度 0.7/1、s 6–16、hfr 左緣改綁 head、移除 hfr chest 斜錨):slip 只在兩側間搬動(Σ ≈1.8),
  窄件面積比(AC8 bad_frac,147 tris 中 4 個就破 1%)先爆。結論:**窄件兩側骨不同 → 改像素**(條併入其中一側,或把另一側框裁邊外推蓋住整條)。

## 3. 錨稽核擴充
- `s4_anchor_audit.py` 把 copy_from 當「錨骨 = @來源件」:切邊 r=3 內必須有來源件;合成錯來源(fox_ears)→ STALE ✅,final 0。
