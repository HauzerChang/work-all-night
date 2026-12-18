#!/usr/bin/env python3
"""chunk384 (j):AC5w ring pad 敏感度校準(s4_weird_fill.py 的 --calib 正對照是「全域離色域」色,任何 pad 都 16/16,無鑑別力)。

python tools/mesh_gen/s4_weird_pad_calib.py <layers> <src.png> <work> --exp-cache d [--pads 32,48,64,96] [--slots a,b] [--json out]
對每個 pad:
  負對照(深洞版)= 本件 V 內圓盤留一,r ∈ {15,30,45}(模擬淺/深隱藏區;真 H 深 60–100px)→ 天然旗標率(門檻 = 該 pad 的 auto thr,同 AC5w)。
  正對照(錯位移植)= 曝光 H 放 7×7 方塊,色取「本件自己的 V 色」(全域色域內)但距方塊 ≥120px 處取,且與方塊 60px 內
           V 色最近距離 ≥ 25(--near,預設 60;chunk384 r2 改 120:真資料 tails 合理毛色最近同色 V 在 76px)(固定、與 pad 無關的局部錯色定義)、與原圖差 ≥ 12 → 召回(≥25/49 px 被判怪)。
目的:挑 pad 使 召回高、深洞負旗標低;而非只看 v45 判定是否翻轉。
"""
import argparse, json, os, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_exposure_census import lab  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('src'); ap.add_argument('work')
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--pads', default='32,48,64,96')
    ap.add_argument('--slots', default='tails_mass,boot_right,hair_main,leg_left,leg_right,boot_left,skirt,sleeve_left')
    ap.add_argument('--n', type=int, default=40); ap.add_argument('--near', type=int, default=60); ap.add_argument('--far', type=int, default=120); ap.add_argument('--json')
    ap.add_argument('--ref-pin', type=int, default=0, help='chunk437:同 s4_weird_fill --ref-pin')
    ap.add_argument('--near-island', type=int, default=0, help='chunk437:>0 = 正對照只放在距 V 針孔小島 ≤N px 處(ring 半徑變化區)')
    ap.add_argument('--hl', type=float, default=0, help='chunk437:同 s4_weird_fill --hl')
    a = ap.parse_args(); wf.RING['pin'] = a.ref_pin; wf.RING['hl'] = a.hl
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); src = lab(cv2.imread(a.src))
    A = argparse.Namespace(layers=a.layers, work=a.work, anims=['Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish'], exp_cache=a.exp_cache)
    out = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in a.slots.split(','): continue
        C, L, hid, V, cnt = wf.slot_data(A, p, src, '/tmp')
        ex = cnt > 0; al = C[:, :, 3] >= 128
        if a.near_island:
            isl = wf.pin_islands(V, al, a.near_island and 64)
            if not isl.any(): print(sid, 'no islands'); continue
            ex = ex & (cv2.distanceTransform((~isl).astype(np.uint8), cv2.DIST_L2, 5) <= a.near_island)
        if V.sum() < 200: continue
        vy, vx = np.nonzero(V)
        # 正對照位置與色(與 pad 無關,先固定)
        rng = np.random.default_rng(1)
        ey, exx = np.nonzero(ex & (cv2.erode(hid.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0))
        tv = cKDTree(np.column_stack([vx, vy])); pos = []
        for i in (rng.permutation(len(ey))[:400] if len(ey) else []):
            y0, x0 = int(ey[i]), int(exx[i])
            near = tv.query_ball_point([x0, y0], a.near)
            if len(near) < 30: continue
            far = np.setdiff1d(np.arange(len(vy)), tv.query_ball_point([x0, y0], max(a.far, a.near)))
            if len(far) < 30: continue
            nc = cKDTree(L[vy[near], vx[near]])
            cand = L[vy[far], vx[far]][::7]; dn, _ = nc.query(cand); cand = cand[dn >= 25]
            if not len(cand): continue
            col = cand[rng.integers(len(cand))]
            sq = np.zeros_like(V); sq[y0 - 3:y0 + 4, x0 - 3:x0 + 4] = True
            if (np.linalg.norm(src[sq] - col, axis=1) < 12).mean() > 0.5: continue
            pos.append((y0, x0, col))
            if len(pos) >= 16: break
        r = {}
        for pad in map(int, a.pads.split(',')):
            wf.RING['pad'] = pad; rng2 = np.random.default_rng(0)
            nat = {}
            for lr in (15, 30, 45):
                vals = []
                for i in rng2.choice(len(vy), min(a.n, len(vy)), replace=False):
                    disc = np.zeros(V.shape, np.uint8); cv2.circle(disc, (int(vx[i]), int(vy[i])), lr, 1, -1); disc = disc.astype(bool) & V
                    if (V & ~disc).sum() < 50: continue
                    dd = wf.dloc(L, V & ~disc, disc, 0.15, al=al); vals.extend(dd[disc].tolist())
                nat[lr] = np.array(vals)
            thr = max(12, 1.5 * float(np.percentile(nat[15], 99.5)))
            hit = 0
            for y0, x0, col in pos:
                L2 = L.copy(); L2[y0 - 3:y0 + 4, x0 - 3:x0 + 4] = col; sq = np.zeros_like(V); sq[y0 - 3:y0 + 4, x0 - 3:x0 + 4] = True
                d2 = wf.dloc(L2, V, sq, 0.15, al=al); hit += int(((d2 > thr) & sq).sum() >= 25)
            r[pad] = {'thr': round(thr, 1), **{f'neg_r{k}': round(float(np.mean(v > thr)), 4) for k, v in nat.items()}, 'pos_hit': hit, 'pos_n': len(pos)}
            print(sid, pad, r[pad], flush=True)
        out[sid] = r
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
