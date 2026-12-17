# rig_v78(chunk 429)— **final**(取代 rig_v76)

= rig_v77(chunk428 V/H 細縫線稿重歸屬,hfl/hfr/skirt r2)+:
1. `s4_pinhole_reown.py --parts skirt`:skirt 3px 封閉針孔 (250,372) 歸 skirt —— 它是 tails 在 skirt 下唯一殘留 V,讓 AC5w ring 參照縮成 3 個暗線稿像素(參照飢餓)。
2. tails_mass AC5p_knn 平塊(x170–240,y250–306,距 V 90–128px)`s4_hf_inject --split 16 --ow 20 --gain 1.6`。
3. skirt 平 tile(chunk428 後 tiles 9→10 觸發 rate 規則)`s4_hf_inject --split 12`。
4. `revert_px.py`:hfr crack_reown 在 (322–324,183–184) 留下的 head/hfr 碎塊還原 v76 值(AC12g 5→1px)。
重現:`bash rig_v78/build.sh [out] [work]`(含 quick 渲染取曝光,~1.5 分;逐位元同 layers_final)。setup 合成 **0px**(max .37)。綁定/曲線同 v76。

## 驗證
- quick(v76 遮罩,不含步驟 4):AC5t_r .104/.096/.079/.056(gate .118)、AC5g ✅ .092、AC5r ✅、AC5h_pool ✅ .582/.661、AC5w 10 / p40 25(v76 12/34)、AC5p_knn 439(= v76)。
- 全閘 r7(步驟 1–3,REF v76):379 項,AC1m 4/4 ✅,唯一回歸 = AC12g/AC12g_r 四動畫(5px>4)→ 步驟 4。`audit_429/gate_r7_table.log`
- **全閘 r8(步驟 1–4,REF v76)**:379 項 **0 回歸**(`gate_table_v76_v78.json`),AC1m 4/4 ✅(setup_max 0);AC5w 10 / p40 25(v76 12/34)、AC5p_knn 439(=)、AC12g 1px(=);
  AC5t_r .104/.096/.079/.056(v76 .098/.080/.065/.046,gate .118 —— HF 注入的代價,餘裕 ≥.014)。
