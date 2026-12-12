# S4:密取樣回歸閘 AC3d/AC14d 與取樣間隱藏孔(chunk401)

## 問題
所有渲染閘只看常規取樣幀(Idle 12、其餘 24)。時窗(slot_vis)或曲線改動、以及「只用取樣姿勢反推」的延伸件,都可能在取樣之間留孔 → 閘全綠但動畫中閃縫。

## 閘
`s4_dense_gate.py <cand_frD> <ref_frD> --order ... --underlay ... [--regular ac3p.json --step 4]`(`rig_v57/dense.sh` 包裝,掛在 `all4.sh` 末行,有 REF 才跑):
- **AC3d**:每密幀 core_max(s4_seam_pocket 核心塊)cand ≤ ref+5 或 <25。
- **AC14d**:每底墊件每密幀外漏超量 ≤20(s4_underlay_leak --interior-ok --ref)。
- **aligned**(自我一致性):密幀 4i 的 core 必須等於常規幀 i → 確認密渲染與常規同 pipeline(四動畫皆 True)。
- **hidden_between**(只報告):非取樣密幀 core_max ≥25 且 > 兩側取樣幀 +5。

## 校準
- 正對照 = chunk400 r4 修前版(a 關 0.49):f23 174px between=True 抓到,24 幀閘全過。掃描 a 關 0.47 ✅ / 0.48–0.50 ❌ / 0.52 ❌(+取樣幀)= 單調。
- 放寬 b/c 時窗(不增孔)不誤報;v57 vs v56 四動畫 worst_inc ≤6。

## 發現
v57(與 v56)四動畫都有取樣間隱藏孔:Swish f41 239px (54,337)、HT f53 78、Idle/Arm 43 (36,325)、Swish f93 83 (114,407)。全在 cluster B 髮|尾楔與 f16–17 尾間縫兩區。

## 教訓
1. 「反推延伸」類修補的需求幀必須來自密取樣,否則只修到取樣姿勢(chunk398–400 皆然)。
2. 舊孔不可當絕對閘(會讓基準版自己 fail);用相對閘守回歸 + 絕對清單驅動修補。
3. 改 key 不跨取樣時刻 → 24 幀渲染逐位元同,只有密閘看得到差異(c 1.36 改善只在密閘可見)。
