#!/usr/bin/env python3
"""chunk392 (t):「同帶參照 → 出帶靜默略過」盲區稽核(AC5p 平塊閘 × AC5w 怪補料閘的色偏掃描)。

AC5p 每 tile 只拿 ring 內「與 tile 均色 ΔLab ≤ cdist(15)」的本件 V 當能量參照,不足 60 個 → ratio=None → tile 靜默略過。
所以「又平、顏色又偏」的補料塊:色偏 > ~15 時 AC5p 看不到;AC5w 要 d_loc > thr(每件 auto = max(12, 1.5×天然 p99.5))才抓。
若某件 thr 明顯 > 15,中間就有「兩閘都看不到」的色偏帶。

python tools/mesh_gen/s4_ref_skip_audit.py <layers> <work> --exp-cache d --p-json ac5p.json --w-json ac5w.json --src src.png
       [--slots a,b] [--deltas 0,8,12,16,20,25,30,40,60] [--n 12] [--sq 36] [--p-fallback none|all] [--json out]
注入:曝光 H 內(eroded)隨機中心放 sq×sq 純色方塊,色 = 方塊位置原色均值(Lab)+ δ·隨機單位方向(L 軸 ±、ab 各向)。
hit_p = 方塊內 AC5p 平 tile 像素 > gate(576);hit_w = 方塊內 AC5w weird(open 2×2)最大塊 > 40;skip = 方塊內 tile ratio=None 比例。
--p-fallback all:AC5p 無同色參照時改用 ring 內全部 V(不限色)當能量參照(候選修補;天然 FP 另以 s4_flat_patch --calib 量)。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_flat_patch as fp  # noqa: E402
from s4_exposure_census import lab  # noqa: E402


def p_flags(ex_sq, ref, L, E, pad, T, k, fallback):
    """回傳 (flat mask, n_tiles, n_skip)。fallback='all' 時無同色參照改用全 ring V。"""
    flat = np.zeros(ex_sq.shape, bool); qy, qx = np.nonzero(ex_sq); nt = ns = 0
    tid = (qy // T) * 10000 + (qx // T)
    for t in np.unique(tid):
        s = tid == t
        if s.sum() < 40: continue
        nt += 1; r = ref.ratio(qy[s], qx[s], L, E, pad, T=T)
        if r is None and fallback == 'all':
            r = ref.ratio(qy[s], qx[s], L, E, pad, cdist=1e9, T=T)
        elif r is None and fallback == 'knn':
            r = ref.ratio(qy[s], qx[s], L, E, pad, T=T, knn=True)
        if r is None: ns += 1; continue
        if r < k: flat[qy[s], qx[s]] = True
    return flat, nt, ns


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--p-json', required=True); ap.add_argument('--w-json', required=True)
    ap.add_argument('--src', required=True); ap.add_argument('--slots')
    ap.add_argument('--deltas', default='0,8,12,16,20,25,30,40,60', type=lambda s: [float(x) for x in s.split(',')])
    ap.add_argument('--n', type=int, default=12); ap.add_argument('--sq', type=int, default=36)
    ap.add_argument('--p-fallback', default='none'); ap.add_argument('--json')
    a = ap.parse_args()
    PJ = json.load(open(a.p_json)); WJ = json.load(open(a.w_json)); src = lab(cv2.imread(a.src))
    pad, T, pgate = PJ['pad'], 12, PJ['gate']; wgate = WJ['gate']
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [s for s in PJ['slots'] if s in WJ['slots']]
    A = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache); tmp = tempfile.mkdtemp()
    out = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, L, hid, V, cnt = wf.slot_data(A, p, None, tmp); ex = cnt > 0
        k = PJ['slots'][sid]['k']; thr = WJ['slots'][sid]['thr']
        for sqz in (a.sq, 30, 26):  # 小件退到 26(仍 > gate 576 px)
            h = sqz // 2; inner = cv2.erode(ex.astype(np.uint8), np.ones((sqz, sqz), np.uint8)) > 0
            cy, cx = np.nonzero(inner)
            if len(cy) >= 5: break
        if len(cy) < 5: out[sid] = {'skipped': 'no room for sq'}; print(sid, 'no room'); continue
        rng = np.random.default_rng(zlib.crc32(sid.encode()) + 392)
        idx = rng.choice(len(cy), min(a.n, len(cy)), replace=False)
        bgr0 = np.ascontiguousarray(C[:, :, :3]); ref = fp.Ref(V, L, fp.energy(bgr0))
        rows = {}
        for d in a.deltas:
            hp = hw = hu = 0; sk = []; real = []
            for j, i in enumerate(idx):
                y, x = int(cy[i]), int(cx[i]); sq = np.zeros(V.shape, bool); sq[y - h:y + h, x - h:x + h] = True; sq &= ex
                base = L[sq].mean(0)
                dr = np.random.default_rng(j * 7 + 1).normal(0, 1, 3); dr /= np.linalg.norm(dr)
                tgt = np.clip(base + d * dr, 0, 255).astype(np.uint8).reshape(1, 1, 3)
                col = cv2.cvtColor(tgt, cv2.COLOR_LAB2BGR)[0, 0]
                bgr = bgr0.copy(); bgr[sq] = col; L2 = lab(bgr); real.append(float(np.linalg.norm(L2[sq].mean(0) - base)))
                E2 = fp.energy(bgr)
                flat, nt, ns = p_flags(sq, ref, L2, E2, pad, T, k, a.p_fallback); sk.append(ns / max(nt, 1))
                ip = int(flat.sum() > pgate); hp += ip
                dl = wf.dloc(L2, V, sq, 0.15); dc = np.linalg.norm(L2 - src, axis=2)
                we = cv2.morphologyEx((sq & (dl > thr) & (dc >= 12)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
                n_, _, st, _ = cv2.connectedComponentsWithStats(we, connectivity=8)
                iw = int(n_ > 1 and st[1:, 4].max() > wgate); hw += iw; hu += max(ip, iw)
            nN = len(idx)
            rows[str(d)] = {'real_d': round(float(np.median(real)), 1), 'p': round(hp / nN, 2), 'w': round(hw / nN, 2), 'u': round(hu / nN, 2),
                            'skip': round(float(np.mean(sk)), 2)}
        # 盲帶 = 兩閘召回皆 < 0.5 的 δ
        blind = [float(d) for d, r in rows.items() if r['u'] < 0.75]
        out[sid] = {'k': k, 'w_thr': thr, 'n': len(idx), 'sq': sqz, 'rows': rows, 'blind_deltas': blind}  # union < 0.75
        print(sid, 'k', k, 'w_thr', thr, 'n', len(idx), 'sq', sqz, 'blind', blind)
        for d, r in rows.items(): print(f"   δ{d:>5s} real {r['real_d']:5.1f}  AC5p {r['p']:.2f} (skip {r['skip']:.2f})  AC5w {r['w']:.2f}  union {r['u']:.2f}")
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
