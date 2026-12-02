# Codex bridge 任務包(切件來源:cut_sam_v4)
由 `s4_bridge_briefs.py` 產生。搬運方式(在你的 Windows 機器上,repo 根目錄):

    python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"
    # bridge 跑完後(out/ 出現 *_filled.png):
    python tools/mesh_gen/s4_bridge_sync.py pull "C:\Users\user\Desktop\切圖補圖研究\bridge"
    git add tools/mesh_gen/s4_data/chunk60/filled && git commit -m "S4: bridge results" && git push

push:複製 `briefs/todo/*.md` → bridge\briefs\todo\,`ref/*` → bridge\ref\。
pull:複製 bridge\out\*_filled.png → repo `chunk60/filled/`,並帶回 logs 的 run/exit 檔供除錯。
驗收由下次排程執行(`s4_bridge_verify.py`:黑區逐像素不變 + 1b 閘 + 目視蒙太奇)。

## 第二輪(chunk 309)
todo 只剩 3 張:01_tails_mass(長髮遮擋增量,以第一輪合成為基底)、06_leg_right(換措辭重試)、07_hair_main(新)。第一輪任務單歸檔於 briefs/round1_done/。

    python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"
    # bridge 跑完後:
    python tools/mesh_gen/s4_bridge_sync.py pull "C:\Users\user\Desktop\切圖補圖研究\bridge" --round 2
    git add tools/mesh_gen/s4_data/chunk60/filled_round2 && git commit -m "S4: bridge round 2" && git push

## 第三輪(chunk 336,自主決策)
todo 6 張:08 leg_right(窄遮罩:只貼靴口)、09 hair_main(小遮罩:髮尾邊 8px)、10 tails_mass(左手/左袖/披帛後方補毛)、
11–13 tail_single_A/B/C(生成單條完整狐尾去背圖,供逐條上骨)。第二輪任務單歸檔於 briefs/round2_done/。

    python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"
    # bridge 跑完後:
    python tools/mesh_gen/s4_bridge_sync.py pull "C:\Users\user\Desktop\切圖補圖研究\bridge" --round 3
    git add tools/mesh_gen/s4_data/chunk60/filled_round3 && git commit -m "S4: bridge round 3" && git push
