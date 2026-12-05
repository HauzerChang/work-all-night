# rig_v21(chunk 358)— AC9c 攜帶缺口閘 + hair_under 底墊件
- 新閘 `tools/mesh_gen/s4_carry_hole.py`(AC9c):
  - **回歸模式**(`--ref <參考 fr>`,run.sh 以 `REF=` 傳入):候選合成 α 做 close(橢圓 15)後的透底孔 − 參考同幀孔(膨脹 2px)∧ 屬某件自身 close 凹口 → 最大新連通塊 ≤ 80。
  - 校準:v20 r3(布角搬走未補底墊)vs v20 final → 178 ❌(未加自身凹口條件時 546);final vs final / final vs r3 → 0 ✅;v20 vs v19 Idle 100 ❌(真的:hair_main 尾尖凹口透底)。
  - **絕對模式**(無 --ref):per-slot 凹口外露 vs setup(大件天然凹口多 → 只作報告;Tail_Swish 抓到 sleeve_left 569 = 左袖後透底縱縫,未解)。
- 新件 `hair_under`(`tools/mesh_gen/s4_underlay.py`,builder cfg `underlay`:插在 tails_mass 之下、綁 hair_main 骨):
  v20 r1 把粉尾尖從 hair_main(上)搬到 tails_mass(下)→ hair_main 凹口 setup 被尾尖補上,尾巴擺走即透底;不能直接 inpaint hair_main(會蓋住 setup 尾尖)。
  - r1 實心+2px 環:setup 改 157 px ❌ → r2 限 setup 已蓋處:setup 0 差,但 f19 成留在原地的暗粉殘影(直邊)→ **final(r3)= --no-pink --feather 10**(α 依距髮淡出,像髮後暗底)。
- `s4_rig_seam_carry.py`:detach 規則把 `*_under` 視為同骨本體件(否則 hair_main↔tails_mass 天然分離縫被誤留,Swish AC3s_c 21→62)。
- 一鍵:`REF=<v20 fr> EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v21/run.sh final <spine-webgl.js> <work> <anim> <N>`;layers:`rig_v20/build.sh` → `rig_v21/build.sh`。
- 目視:`eval/tip_swish_v20_vs_r2_f19_f03.png`(r2 殘影)、`eval/tip_swish_v20_r3f6_r3f10_f19_f03.png`(v20 / feather6 / feather10)、`eval/ac9c_abs_v20_Tail_Swish.png`(左袖後透底)。
