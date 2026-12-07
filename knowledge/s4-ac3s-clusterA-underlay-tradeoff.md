# S4 chunk371:AC3s 長期 ❌ 分解 + 底墊「補縫 ↔ 外漏」取捨(負結果)+ AC14u 底墊外漏閘

## 結論
1. v33 AC3s 失敗元件分三群(探針:元件外環各 slot α≥128 比例 / 元件內 α>0 比例 / setup 由誰蓋):
   **A** 髮尾交界 x24–74,y270–345(四動畫主因)、**B** Swish 袖/尾 x103–128,y405–418、**C** Swish 腿/袖/hair_under2 x188–204,y485–500。
2. cluster A 用底墊補(加實 feather、依接縫足跡外擴)能讓 Idle/Arm AC3s 首次過、HT 392→164、Swish 885→450,
   且**保留驗證**(外擴不用 HT 足跡,HT 仍 180)證明不是對閘過擬合 —— **但目視綠底發現尾巴輪廓外的實心暗塊**。
3. 新閘 **AC14u**(`s4_underlay_leak.py`):底墊 α≥128 且無上層件蓋、又在「其他所有件聯集 close15」之外 = 外漏。
   正對照 r4(目視暗塊)漏量 5.6–6×;負對照 v33 為基線。v33 自身也有 627–4421px 柔邊漏(feather 10 的淡暗暈)。
4. 取捨定量:外擴 2614px 中 1521 會在某幀外漏,加實 191px 中 171 外漏 → 補縫與外漏是**同一批像素的不同相位**。
   綁 head 的底墊(hair_under)無法同時滿足;改綁 chest/hip 更差;剪除外漏像素 → 增益幾乎全失。
5. 尾巴後方延續(tails_under,同 tails 徑向鏈)碰不到 cluster A:cluster A 尾側(trailing side)外面是**背景口袋**(setup 透明,
   距 ≤13.4px),沒有 setup 隱藏區可延伸 → cluster A 是**既有背景口袋隨頭鏈/髖鏈視差變寬**,不是裂縫。

## 教訓
- **底墊類修補一定要量「外漏」**:AC3s/AC9c/AC12* 都只看輪廓內;往外長的暗塊全部漏抓。綠底(非角色暗色)目視才看得到。
- 補縫像素若會跟著上層錯相位移動,先算「每像素補縫幀數 vs 外漏幀數」再動手。
- chain 清單插入新項會改 extra_anim 時間軸(Swish tl_* 不同)→ 新增 chain 要 append 在尾端並比對 bone timelines 全同。

## 工具
- `s4_underlay_solidify.py`:feather 底墊反推距離重算 α(只在 setup 被蓋處)。
- `s4_underlay_grow.py`:依接縫遮罩足跡外擴底墊(`--verts` 可逐幀逆仿射回 setup 座標)。
- `s4_underlay_prune.py`:撤銷「任一幀外漏」的外擴像素(還原 base α)。
- `s4_underlay_leak.py`:AC14u 外漏閘(`--ref` 對上一版逐幀超量 ≤ tol)。
- `s4_behind_extend.py`:件在上層件後方的延續面(新底墊件,cfg underlay + chain 綁骨)。
資料:`tools/mesh_gen/s4_data/chunk60/exp371_underlay/`(README 輪次表、results.json、eval/ac14u)。
