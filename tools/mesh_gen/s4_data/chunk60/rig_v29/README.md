# rig_v29(chunk366)— 剩餘框裁邊點集錨收尾:AC11c(nat) 四動畫首次全過

layers / rest_fg 不變(沿用 `rig_v25/layers_final`、`rig_v25/rest_fg_v25.png`),基底 `rig_v28/cfg_final.json`,只改 anchor2。
pts 全取自 `rig_v28/edges_v27_HT.json`(census `--edges-out`)。

- **rest_head ← ears**:fox_ears 是 `ears` 骨上的 region,下緣 y=70(x276–292)框裁蓋 rest_head → rest_head 該 17 點綁 `ears`(s14)。
- **hair_front_left ← head**:head(head 骨 region)框裁 x249–254 y114–134 蓋 hfl → hfl 該 57 點綁 `head`(s12)。
- **earrings 分區**:chunk365 copy_from hfr 的 pts(x=326 y160–188)與 head 錨 pts(x=318 y153–167)在 y160–167 重疊、窄條內互相覆蓋 → copy pts 限 y≥170(19 點),上段給 head、下段給 hfr。

| 輪 | 內容 | AC11c(nat) I/HT/A/S | fox\|rest_head(max/over) A | head\|hfl HT | head\|ear HT | hfr\|ear HT | AC8 | 結果 |
|---|---|---|---|---|---|---|---|---|
| v28 | REF | 2/3/2/2 | 1.15/10 | 1.34/54 | 1.07/11 | 0.73/1 | ✅ | — |
| r1 | rest_head pts→ears s10 | 1/2/1/1 | 0.34/0 | 1.34/54 | 1.07/11 | 0.73/1 | ✅ | 保留 |
| r2 | + hfl pts→head s8 | 0/1/0/0 | 0.34/0 | 0.23/0 | 1.07/11 | 0.73/1 | ✅ | 保留 |
| r3a | s6/s5(敏感度) | 0/1/0/0 | 0.63/3 | 0.52/1 | 1.07/11 | 0.73/1 | ✅ | 邊界,棄 |
| r3b | s14/s12 | 0/1/0/0 | 0.19/0 | 0.11/0 | 1.07/11 | 0.73/1 | ✅ | 採 s |
| r3c | r2 + earrings copy pts y≥170 | 0/0/0/0 | 0.34/0 | 0.23/0 | 0.90/3 | 0.73/5 | ✅ | 採分區 |
| **r4/final** | r3b + r3c | **0/0/0/0** | 0.19/0 | 0.11/0 | 0.90/3 | 0.73/5 | ✅ | **final** |

final:其他閘四動畫與 v28 逐行相同(僅 AC13f Arm mean 4.5→4.6);AC9c(REF v28)全 0;setup 與 v28 像素差 0;錨稽核 24 錨 0 bad;rest_head AC8 r 0.71–1.29(同 v28)。
⚠️ 耳飾條(Head_Tilt)仍有 slip 0.90 / 0.73,只是超門檻 px 數(3、5)< minlen 8 → 計數閘過,不是滑移歸零;改像素(耳飾背景髮歸 head/hfr、只留墜飾本體)仍是可選後續。
目視 `eval/cmp_head_v28_v29_Head_Tilt.png`(上 v28、下 v29,f00/05/11/17):無新瑕疵。

一鍵:`bash tools/mesh_gen/s4_data/chunk60/rig_v28/all4.sh final <rt> /tmp/w28 /tmp/none`(REF;AC9c 段會因無 REF 報錯、其餘有效)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v29/all4.sh final <rt> /tmp/w29 /tmp/w28`(需 `NODE_PATH=$(npm root -g)`)。
