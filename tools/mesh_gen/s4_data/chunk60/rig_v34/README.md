# rig_v34(chunk372)— 評估器版:rig = v33(cfg_final 同 v33,layers = `rig_v33/layers_final`),run.sh 加 AC3p + AC14u 全底墊

## 新閘
- **AC3p**(`s4_seam_pocket.py`):重現 AC3s 接縫遮罩(4 動畫與 s4_rig_eval 逐幀相同),元件若「本幀透明連通區含 setup 透明像素(conn)」
  且「setup 合成中到透明的距離中位數 dbg ≤ 14」且 ≤100px → **pocket**(setup 背景口袋隨部件視差變寬,cluster A)不計;其餘 = core,門檻同 AC3s(每幀 ≤60、最大 <25)。
  - 正對照(合成裂縫:16 件 × 平移 6/10/14px × 4 向,Idle f0 / HT f6 / Swish f10,增量 ≥25px 共 128 例):AC3p 旗標 **107/128 = 84%**,裂縫像素召回 **97.7%**(`eval/ac3p_synth_calib.json`)。
    漏抓 21 例全是「開進既有 setup 口袋」的縫(sleeve_left −14、tails_mass 上移、rest_torso 左移、fox_ears)= 本閘語意的盲區,記錄在案。3px 平移 0 例出縫(各件重疊足夠)。
  - 負對照(真實 cluster A):v33 Idle/HT/Arm **AC3p ✅**(core 26/100/45),Swish ❌(core 312 = cluster B 楔尖 f16 73、f17 160 + f13 封閉型 A 59)。
- **AC14u 全底墊**:對 cfg `underlay` 每一件跑 `s4_underlay_leak.py`(REF = 上一版)。v33:hair_under 627/1936/1170/4421(= 基線)、hair_under2 0/0/0/0。

## cluster B 修補 3 輪(全部負結果,rig 不變)
| 輪 | 內容 | Swish seam / core | tails_back AC14u 漏 | 判定 |
|---|---|---|---|---|
| final(v33) | — | 885 / 312 | — | 基線 |
| r1h / r1a | `s4_band_underlay.py` tails_mass 在 sleeve_left 外 16px 帶、dmin 14 → tails_back 綁 hip / arm_l | 2698/1959、2391/1610 | 5842、6823(Arm 133) | 更差 |
| r2a/b/c | 只取深處(dmin 25/25/32,帶 16/10/16),hip | 1816/1243、1670/1097、1327/754 | 1248、770、57 | 更差:靜止背襯把張開的楔**封成**內部洞,B 從 f16–17 擴到 f16–23 |
| r3c/a/b | Swish tails chain rot × 0.9/0.8/0.6 | 1185/730、1376/882、735/205 | — | 非單調(縫換幀出現);0.6 AC9c ❌、AC4 38.7 |
結論:cluster B 是尾巴扇面張開的**楔尖**(楔口向外通背景),不是可背襯的裂縫;靜止背襯/降幅都不收斂。
其他動畫 r1/r2 全閘與 v33 相同(tails_back 不出現在非 Swish)。

## 重現
`bash rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none` → `rig_v32/all4.sh final <rt> /tmp/w32 /tmp/w31` → `rig_v33/all4.sh final <rt> /tmp/w33 /tmp/w32` → `bash tools/mesh_gen/s4_data/chunk60/rig_v34/all4.sh final <rt> /tmp/w34 /tmp/w33`(`NODE_PATH=$(npm root -g)`)。
實驗 layers:`python tools/mesh_gen/s4_band_underlay.py --layers rig_v33/layers_final --out /tmp/s4/L_r2c --from tails_mass --near sleeve_left --name tails_back --setup /tmp/w33/final/Idle/fr/setup.png --r 16 --dmin 32`(cfg_r* 的 layers 指 /tmp,需先重產)。
目視 `ac3p_v33_HT_Arm_Swish.png`(青 = pocket、洋紅 = core;HT f/Arm/Swish 最大縫幀)。
