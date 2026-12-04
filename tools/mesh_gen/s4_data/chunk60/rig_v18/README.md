# rig_v18(chunk 355)— AC12d co-move 校正 + 袖口內側綁腕 + 隱藏縫底墊換色
- 起因:rig_v17 Arm_Sway AC12d sleeve_left 171 ❌(v14 起既有)。
- **查因 1(閘)**:f17 的 171 px 反推回袖 setup 位置,147 px 在 setup 下方 = hand_left,且袖/手在該處同移(Δ≈1.5px)→ 是「袖口內陰影跟手剛性平移」,外觀與 setup 相同,舊閘以「同螢幕位置 setup 亮」誤判。
  → `s4_dark_carry.py --spine --verts`:旗標像素若其下層件與 setup 時相同且同移(|r−q|≤3px)則排除;`--q-out` 輸出殘留的 setup 位置聯集(修圖目標)。
  校準:正對照 v13 sleeve 舊 388 → 新 330 ❌(仍抓到);負對照 hand_left 21→21;v17 sleeve 171→87(殘留為真)。
- **查因 2(殘留 87)**:≈110 px 在手外緣 0–4px 帶(袖尖 sl_tip 相對手滑 ~2px 露出)、≈59 px 是 v14 keep_swish_seam 縫底墊(setup 被 hair_main 蓋住、下層 leg/tails 同位置也是暗縫)。
- 修法:
  - cfg:sleeve_left chain 加 anchor2 `hand_l` 線 (184,450)-(186,495) s40 strength 1.0(袖口內側貼腕)。
  - layers:`s4_pad_recolor.py` 把隱藏縫底墊(keep-mask ∧ 被上層蓋住 ∧ 暗中性,111 px)換色:抄下層(r6)無效(下層也暗);3×3 洋蔥(r7)退回暗鄰;**袖亮布中位數(r8)→ AC12d 2,但 Swish 縫裡變淡色斑;混到 Y≈85(r9 = final)**。被蓋住 ⇒ setup 只變 23px>8(hand_l 權重量化);α 不變 ⇒ Swish 縫覆蓋不變(AC3s_c ✅)。
- 一鍵:`EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v18/run.sh final <spine-webgl.js> <work> <anim> <N>`(run.sh 的 AC12d 已帶 --spine/--verts)。layers 重現:`build.sh`。
