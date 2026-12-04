# rig_v15(chunk 352)— 右手漏切指尖認領 + 右手曝光區重補(rest_tails_r)
- 起因:AC12d 全件普查(淺色件 sash/skirt/tag/boot 全過,普查目標已答)順帶抓到 Arm_Sway 右手區 rest_tails_r 189 / hand_right 55。
  目視:手擺 ±7px 時,(a) 左側留 **幽靈指尖**(SAM 切 hand_right 太緊,指尖 122 px 留在 rest);(b) 手下 rest 是淡色手形糊塊 + α 細縫;(c) 指縫透出的暗背景被切進手層。
- 修法(`build.sh`,md5 重現):
  1. `s4_grabcut_claim.py`:原圖 GrabCut(手層 α 為 FGD 種子、距手 >14 為 BGD)→ 認領 122 px 指尖進 hand_right(RGB=原圖、α=255)。
  2. 曝光圖 `s4_exposed_hidden.py --setup-slots`(新:支援不在 manifest 的 rest_* region)+ `s4_rest_part.py` 包成臨時件 → `s4_zone_gate.py --front hand_right --dilate 12` 取 zone。
  3. `s4_patch_fill.py --src_box 392,515,458,650 --em 3 --poisson --ring 2 --zone_alpha 8 --zone_alpha_k 5` → `s4_rest_merge.py` 併回 rest。
  4. `s4_halo_transfer.py --interior 15 --ymax 85 --roi 410,525,430,553`(新 `--interior/--roi`:只轉不觸外緣的指縫暗塊;外輪廓線屬手不動)。
  5. `s4_rest_slit_fill.py`:手下 rest α 細縫(close9)補實 —— 否則指縫打開後露出純黑洞(r4 教訓)。
- 新閘:**AC10f** `s4_leftover_count.py`(漏切殘留:claim 遮罩內、前件已移走、仍是原末梢色;門檻 = 原圖平移 6px 機率中位)。
  **AC5h_hr**(zone_gate on rest_tails_r/hand_right;注意 TELEA 校準只 6/30 → Er 在此區鑑別力弱,靠 line/hole/目視)。
- setup 改變 206 px(ring 2:指尖外緣一圈,AC1 ✅);無 ring 版 10 px 但 f20/f23 留淡色指尖殘點 → 取 ring 版。
- 目視:`eval/hand_right_v14_vs_final.png`(上 v14、下 final;Arm_Sway setup/f05/f10/f15/f20/f23)。
- `run.sh` 尾端加 AC5h_hr / AC12d hand_right / AC10f。layers 只改 `09_hand_right.png`;rest_fg = `rest_fg_v15.png`。
