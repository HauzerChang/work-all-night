#!/usr/bin/env python
"""chunk398 (a2):擺動件「甩開後自身邊緣露底」→ 反推所需隱藏延伸,補進該件 layer。
問題:Tail_Swish 中 tails_mass 左擺 20–40px,原本貼著 leg_left 左緣的尾巴右緣跟著離開 → 腿左緣/手與腿之間露出透明楔
(setup 不透明 → 無種子,pocket_underlay 不適用;靜止底墊會在尾巴擺動時變成不跟手的幽靈)。
做法:對各動畫各幀的「渲染透明 & 原圖有內容(L≥lmin)& 在 bbox 內」像素 q,用該件鄰近頂點(K 近鄰,frame 世界座標 → uv 圖層座標)
最小平方仿射把 q 反推回圖層座標 p;p 落在圖層透明處、距現有 alpha ≤maxd、且 setup 時被上層件蓋住(上層 α 聯集 ≥cover)→ 收進延伸 E。
setup 不變的保證:E 只收 setup 被上層不透明件蓋住的 p(需 --cover-prefix setup;預設 f00 = rig_v55 實際用法,setup 多補 8px 原透明孔)。色:E 由本件既有像素 TELEA 外推(不取別件色)。
用法:python s4_tail_extend.py <layers> <out_layers> --slot tails_mass --work <all4 W/final> --anims Idle,Head_Tilt,Arm_Sway,Tail_Swish
       --src <src.png> --bbox x0,y0,x1,y1 [--maxd 50] [--k 12] [--grow 2] [--mask-out png]
"""
import argparse, json, os, shutil, glob
import cv2, numpy as np
from scipy.spatial import cKDTree

W0, H0 = 460, 898


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('out')
    ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--work', required=True)
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish')
    ap.add_argument('--src', required=True); ap.add_argument('--bbox', required=True)
    ap.add_argument('--maxd', type=float, default=50); ap.add_argument('--k', type=int, default=12)
    ap.add_argument('--lmin', type=float, default=13); ap.add_argument('--grow', type=int, default=2)
    ap.add_argument('--cover', type=int, default=250); ap.add_argument('--mask-out')
    ap.add_argument('--setup-anim', default='Idle')
    ap.add_argument('--cover-prefix', default='f00', help='上層覆蓋取自 <setup-anim>/fr/slots/<prefix>_*.png。rig_v55 final 用 f00(Idle t=0,非嚴格 setup → setup 多補 8px 原本透明孔);嚴格 setup 不變請用 setup')
    ap.add_argument('--protect', default='', help='chunk398 r4:逗號分隔件名(例 pocket_under)。各幀該件為可見最上層(α≥250 且其他件 α<128)的像素反推回本件圖層 → 禁止延伸(本件 H 不得在動作中蓋住該件 setup 可見內容 = AC1m wrong-top)')
    ap.add_argument('--protect-grow', type=int, default=2)
    ap.add_argument('--pad', default='0,0,0,0', help='chunk399:L,T,R,B 擴大本件圖層畫布(region 底墊延伸超出原畫布時用;manifest offset/size 同步更新,uv 映射加 pad 偏移)')
    ap.add_argument('--seam-close', type=int, default=0, help='chunk399:>0 時缺口只收 close_K(該幀渲染 α≥128) 內的透明像素(楔/縫),不收開放到外部的大片(擺走後原圖位置 = 動作固有的空)')
    ap.add_argument('--close-excl-self', action='store_true', help='chunk399:--seam-close 的閉運算只用「其他件」per-slot 渲染(f??_<slot>.png),不含本件')
    ap.add_argument('--min-dbg', type=float, default=0, help='chunk399:>0 時缺口只收距 setup 透明區(<setup-anim>/fr/f00 α<128)≥ 此值的像素(= AC3p 非口袋的深楔;口袋變寬/開口不收)')
    ap.add_argument('--frames', default='', help='chunk400:逗號分隔幀號,只用這些幀的缺口(幀相依顯示件用)')
    a = ap.parse_args()
    FR = set(int(x) for x in a.frames.split(',') if x)
    pl, pt, pr, pb = map(int, a.pad.split(','))
    x0, y0, x1, y1 = map(int, a.bbox.split(','))
    src = cv2.imread(a.src)[..., :3]
    L = cv2.cvtColor(src, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * (100.0 / 255.0)
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    part = next(p for p in man['parts'] if p['id'] == a.slot)
    ox, oy = part['offset']; pw0, ph0 = part['size']
    lay = cv2.imread(os.path.join(a.layers, part['file']), -1)
    if pl or pt or pr or pb:
        lay = cv2.copyMakeBorder(lay, pt, pb, pl, pr, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        ox, oy = ox - pl, oy - pt
    ph, pw = lay.shape[:2]
    alpha = lay[..., 3] > 0
    # setup 上層覆蓋(setup-anim f00 的 per-slot 渲染,slot 順序取該動畫 spine json)
    sdir = os.path.join(a.work, a.setup_anim)
    order = [s['name'] for s in json.load(open(os.path.join(sdir, 'spine', 'jiuwei.json')))['slots']]
    above = order[order.index(a.slot) + 1:]
    cov = np.zeros((H0, W0), np.uint8)
    for s in above:
        f = os.path.join(sdir, 'fr', 'slots', '%s_%s.png' % (a.cover_prefix, s))
        if os.path.exists(f): cov = np.maximum(cov, cv2.imread(f, -1)[..., 3])
    covered = cov >= a.cover
    box = np.zeros((H0, W0), bool); box[y0:y1, x0:x1] = True
    if a.min_dbg > 0:
        s0 = cv2.imread(os.path.join(sdir, 'fr', 'f00.png'), -1)[..., 3] >= 128
        dbg = cv2.distanceTransform(s0.astype(np.uint8), cv2.DIST_L2, 5)
        box &= dbg >= a.min_dbg
    dist_l = cv2.distanceTransform((~alpha).astype(np.uint8), cv2.DIST_L2, 5)
    E = np.zeros((ph, pw), bool); stats = {}; F = np.zeros((ph, pw), bool)
    prot = set(x for x in a.protect.split(',') if x)
    for an in a.anims.split(','):
        d = os.path.join(a.work, an)
        va = json.load(open(os.path.join(d, 'verts_all.json')))['slots'][a.slot]
        uv = np.array(va['uv']).reshape(-1, 2) * [pw0, ph0] + [pl, pt]          # 圖層座標(含 pad 偏移)
        fs = sorted(glob.glob(os.path.join(d, 'fr', 'f[0-9]*.png')), key=lambda p: int(os.path.basename(p)[1:-4]))  # chunk403:數值排序(8× 密幀 f100+ 字典序會錯配頂點)
        n_gap = n_map = n_new = n_vis = n_prot = 0
        for fi, fr in enumerate(va['frames']):
            if fr is None or fi >= len(fs) or (FR and fi not in FR): continue
            im = cv2.imread(fs[fi], -1)
            gap = (im[..., 3] < 128) & box & (L >= a.lmin)
            if a.seam_close > 0:
                op = (im[..., 3] >= 128).astype(np.uint8)
                if a.close_excl_self:  # chunk399 r3:閉運算只用其他件(= AC14u 外漏閘的 closure)→ 延伸構造上不露在其他件輪廓外
                    op = np.zeros((H0, W0), np.uint8)
                    pref = os.path.join(d, 'fr', 'slots', os.path.basename(fs[fi])[:-4] + '_')
                    for g in glob.glob(pref + '*.png'):
                        if g[len(pref):-4] != a.slot: op |= (cv2.imread(g, -1)[..., 3] >= 128).astype(np.uint8)
                gap &= cv2.morphologyEx(op, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.seam_close,) * 2)).astype(bool)
            ys, xs = np.nonzero(gap)
            n_gap += len(xs)
            wv = np.array(fr).reshape(-1, 2); img = np.c_[wv[:, 0] + W0 / 2, H0 - wv[:, 1]]
            tree = cKDTree(img)
            if prot:
                pv = np.zeros((H0, W0), bool); oth = np.zeros((H0, W0), bool)
                pref = os.path.join(d, 'fr', 'slots', os.path.basename(fs[fi])[:-4] + '_')
                for g in glob.glob(pref + '*.png'):
                    nm = g[len(pref):-4]; al = cv2.imread(g, -1)[..., 3]
                    if nm in prot: pv |= al >= 250
                    else: oth |= al >= 128
                pys, pxs = np.nonzero(pv & ~oth)
                if len(pxs):
                    qq = np.c_[pxs, pys].astype(float); _, i2 = tree.query(qq, k=a.k); n_prot += len(qq)
                    for j in range(len(qq)):
                        M = np.linalg.lstsq(np.c_[img[i2[j]], np.ones(a.k)], uv[i2[j]], rcond=None)[0]
                        p = np.r_[qq[j], 1] @ M; px, py = int(round(p[0])), int(round(p[1]))
                        if 0 <= px < pw and 0 <= py < ph: F[py, px] = True
            q = np.c_[xs, ys].astype(float)
            dd, ii = tree.query(q, k=a.k)
            for j in range(len(q)):
                P = img[ii[j]]; U = uv[ii[j]]
                A = np.c_[P, np.ones(len(P))]
                M = np.linalg.lstsq(A, U, rcond=None)[0]
                p = np.r_[q[j], 1] @ M
                px, py = int(round(p[0])), int(round(p[1]))
                if not (0 <= px < pw and 0 <= py < ph): continue
                n_map += 1
                if alpha[py, px] and lay[py, px, 3] >= 128: continue  # 已有像素(透明另有原因,如上層)
                if dist_l[py, px] > a.maxd: continue
                if not covered[py + oy, px + ox]: n_vis += 1; continue
                if not E[py, px]: n_new += 1
                E[py, px] = True
        stats[an] = {'gap_px': n_gap, 'mapped': n_map, 'new': n_new, 'setup_visible_rej': n_vis, 'protect_px': n_prot}
    # 收斂:閉運算填反推散點間隙 + grow,仍限 setup 被蓋
    cv_l = covered[oy:oy + ph, ox:ox + pw]
    E = cv2.morphologyEx(E.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    if a.grow > 0:
        E = cv2.dilate(E.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)).astype(bool)
    E &= cv_l & ~(lay[..., 3] >= 128)
    if F.any():
        Fd = cv2.dilate(F.astype(np.uint8), np.ones((2 * a.protect_grow + 1,) * 2, np.uint8)).astype(bool)
        n_forbid = int((E & Fd).sum()); E &= ~Fd
    else: n_forbid = 0
    # 色:本件既有像素 TELEA 外推
    known = lay[..., 3] >= 128
    ys, xs = np.nonzero(E)
    out = lay.copy()
    if len(xs):
        yb0, yb1 = max(0, ys.min() - 40), min(ph, ys.max() + 41); xb0, xb1 = max(0, xs.min() - 40), min(pw, xs.max() + 41)
        sub = (slice(yb0, yb1), slice(xb0, xb1))
        unk = (~known[sub]).astype(np.uint8) * 255
        rgb = np.ascontiguousarray(lay[sub][..., :3])
        fill = cv2.inpaint(rgb, unk, 6, cv2.INPAINT_TELEA)
        e = E[sub]
        o = out[sub]; o[..., :3][e] = fill[e]; o[..., 3][e] = 255; out[sub] = o
    if os.path.abspath(a.out) != os.path.abspath(a.layers):
        if os.path.exists(a.out): shutil.rmtree(a.out)
        shutil.copytree(a.layers, a.out)
    cv2.imwrite(os.path.join(a.out, part['file']), out)
    if pl or pt or pr or pb:
        mo = json.load(open(os.path.join(a.out, 'manifest.json')))
        for pp in mo['parts']:
            if pp['id'] == a.slot: pp['offset'] = [ox, oy]; pp['size'] = [pw, ph]
        json.dump(mo, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    rep = {'slot': a.slot, 'E_px': int(E.sum()), 'forbid_removed': n_forbid, 'F_px': int(F.sum()), 'per_anim': stats, 'args': vars(a)}
    json.dump(rep, open(os.path.join(a.out, a.slot + '_extend_report.json'), 'w'), ensure_ascii=False, indent=1)
    if a.mask_out:
        vis = src.copy(); Ea = np.zeros((H0, W0), bool); Ea[oy:oy + ph, ox:ox + pw] = E
        al = np.zeros((H0, W0), bool); al[oy:oy + ph, ox:ox + pw] = alpha
        vis[al] = (vis[al] * 0.6 + np.array([255, 200, 0]) * 0.4).astype(np.uint8)
        vis[Ea] = (vis[Ea] * 0.3 + np.array([255, 0, 255]) * 0.7).astype(np.uint8)
        cv2.imwrite(a.mask_out, cv2.resize(vis[y0 - 20:y1 + 20, x0 - 20:x1 + 60], None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
    print(json.dumps({k: rep[k] for k in ('E_px', 'forbid_removed', 'F_px', 'per_anim')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
