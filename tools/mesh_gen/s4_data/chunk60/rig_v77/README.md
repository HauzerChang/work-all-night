# rig_v77(chunk 428)— ⚠ 候選,**非 final**(final 仍 rig_v76)

= rig_v76 + (i2d2) **V/H 細縫線稿重歸屬**(`s4_crack_reown_fix.py --r 2`,hair_front_left/right、skirt;綁定/曲線/時窗同 v76)。
重現:`bash rig_v77/build.sh`(= chunk428 quick 候選 c1,逐位元同)。setup 合成 **0px**(max .37)。

## quick(c1,v76 quick 遮罩)
- AC5t_r .104/.085/.067/.048(v76 .098/.080/.065/.046;gate .118 全 ✅)、AC5g ✅、AC5r ✅、AC5h_pool ✅ .580/.660;
  逐件旗標 hfl/hfr/skirt → 只剩 hfr(.606/.56);hfl、skirt 變不可判(縫邊是 null 來源,見 knowledge 教訓 2)。

## 擋 final 的項
- 全閘 v77a(+hfr r4)`audit_428/gate_v77a_summary.txt`:AC1m 4/4 ✅,但 **All/AC5w(12→41)、AC5w_p40(34→438)、AC5p_knn(439→615) 回歸**,皆 tails_mass @(241–260,337–375)。
  原因:tails 在 skirt 縫上原本可見(V)的暗色像素被重歸屬後變 H/失去 → AC5w ring 參照不再含暗色,**v76 起就存在的 tails H 暗色塗抹**被看見(`/tmp` 目視 tails 層 bbox 內暗紫塊)。
- r5 `--clean-behind` 未改善 AC5w,反增 AC12g(earrings/hfr 碎塊 5px > 4)→ 棄用(`audit_428/gate_r5_cleanbehind.log`)。
- c1 本身未跑全閘(與 v77a 差 hfr r4)。下一步:修 tails H 暗塊(TELEA/毛流 LIC,限 front 下)→ 全閘。
