# S4:平塊紋理閘 AC5p 與紋理注入(chunk385)

## 問題
補料「顏色對、紋理平」(patch_fill 方塊、TELEA、hidden_flat_fix 平黑)在動作中露出 = 一塊塑膠感方斑。
- AC5w / AC5x 只看色 → 抓不到。
- AC5t 以全件可見區為參考、看全件 flag 比例 → 大件(tails_mass 240 tile)被稀釋;且天然平區(白毛)同樣 flag。

## 判據(`tools/mesh_gen/s4_flat_patch.py`)
- 局部、同色參考:tile 的 HF 能量 / ring(距 V 最近 + 48)內**同色**(ΔLab ≤ 15)V 像素 HF 能量中位。天然平區的同色鄰居也平 → ratio ≈ 1。
- k = min(0.5, 天然 p2);gate = 平 tile 率 ≤ 3× 天然率 且 最大塊 ≤ 4 tile。

## 校準教訓(三次 miscalibration 的延續)
1. **洞緣階梯污染**:能量用 box9 → 洞內外色階會貢獻邊能量;均色填的正對照只有 28–80% 召回。量洞心才對。
2. **共用 rng = 子集執行結果漂移**:每件獨立種子(crc32(slot)),否則 `--slots` 子集 k 不同 → build.sh 重現失敗。
3. **校準幾何要與真量測同幾何**:真 tile 12×12 → 負/正對照也量洞心 12×12;較大內核中位數較穩 → 天然 p2 偏高、真資料假旗標偏多。
4. TELEA 不一定「平」:在有梯度的件(腿)上 TELEA 保梯度 → 不能當平的正對照;均色填才是定義性正對照。
5. tails_mass 天然 p2 > 0.5 → k 被 kmax 0.5 封頂(大件紋理分布寬)。

## 修法(`tools/mesh_gen/s4_hf_inject.py`)
LP(σ2.5) 保留補料色 + 本件 V 同色處的 HF(整塊位移搜尋,要求來源整塊在 V 內)。
- 來源紋理不足懲罰 ew:ew 8 時 boot_right 主塊挑到 E 比 0.30 的平來源(色最近)→ ew 40 修正。
- 色閘副作用小(AC5w/AC5x worst 不變,Σw +5%)。
- rig_v47:tails_mass 0.145→0.008、boot_right 0.239→0.021;220 項閘 0 回歸;setup 逐位元同。

## 未解
- skirt 4/8 曝光 tile 平(左緣 sheer 袖下平滑漸層 385px)— tiles<10 只看塊而放行;目視為輕微。
- LP 保留補料低頻 → patch_fill 方塊的**低頻邊界**(方形色階)仍在;要去需 LP 層也重建(下一步候選)。
