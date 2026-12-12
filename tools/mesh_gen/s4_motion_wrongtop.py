#!/usr/bin/env python3
"""chunk380 AC1m:動作幀 wrong-top(AC1b 延伸到動畫)—— 上層件的「隱藏補料」(setup 時被更上層蓋住的像素)
在動作中蓋到下層件「setup 可見內容」上,且兩者顏色明顯不同。

AC1b 只驗 setup:補料畫在下層可見內容之上。動作幀裡,件相對移動會讓上層件的補料滑到下層可見內容上
(例:head 傾斜時頸部補料蓋到 choker 領結)。沒有原圖真值,所以改用「來源類別」:每件 layer 像素分為
V(setup 時該件就是最上層可見 = 原圖內容)與 H(隱藏補料 = 猜的)。

兩個子指令:
  make-code <layers> <rest_fg> <setup_fr> <out_layers> <out_rest_fg>
      產「類別碼」layers:RGB 改成 V=(0,0,255)(BGR 紅)、H=(0,255,0)(綠),α 不變;rest_fg 同(V = setup 最上層是任一 rest_*)。
      setup_fr = PER_SLOT 渲染目錄(需 slots/setup_<slot>.png 與 ../spine/jiuwei.json)。
  eval <real_fr> <code_fr> [--thr 40] [--min-area 20] [--json] [--png] [--ref <ref_real_fr> <ref_code_fr>]
      real_fr / code_fr = 同 cfg(只換 layers/rest_fg)同動畫同幀數的 PER_SLOT 渲染。
      每幀每像素:T = draw order 最上層 α≥250 件;T 碼為 H,且其下有 α≥250、碼為 V 的件 L,
      max_c|rgb_T − rgb_L| > thr → 旗標。median3 去噪後連通塊 ≥ min_area。
      setup 也算(基線;v41 修後應 0);報告每幀塊數/面積、最大塊與 (T,L) 對。
      每塊再算 thick = 2×塊內最大距離變換、rel = 塊內 T 與 L 的 setup 來源座標差中位數(碼 G/B 通道編 setup 畫布 x/y)。
      thick ≤ rel + tol(4,碼量化 ~3.5px)= 位移帶(件相對移動自然露出的邊,物理上合理)→ 不算;
      thick > rel + tol = wrong-top(補料蓋住下層可見內容的厚度超過位移能解釋)。
      AC1m:每幀 wrong-top 塊數 ≤ gate(0)。--ref 給時另報每幀相對 REF 的新增旗標最大塊。
"""
import argparse, glob, json, os, shutil, sys
import cv2, numpy as np

V = np.array([0, 0, 255], np.uint8)
H = np.array([0, 255, 0], np.uint8)


def order_of(fr):
    return [s['name'] for s in json.load(open(os.path.join(fr, '..', 'spine', 'jiuwei.json')))['slots']]


def top_map(fr, prefix, order, thr=128):
    top = None
    for i, s in enumerate(order):
        f = os.path.join(fr, 'slots', f'{prefix}_{s}.png')
        if not os.path.exists(f):
            continue
        a = cv2.imread(f, -1)[:, :, 3]
        if top is None:
            top = np.full(a.shape, -1, np.int16)
        top[a >= thr] = i
    return top


SX, SY = 459 / 255., 897 / 255.   # 碼:B(=R in BGR idx2)=V/H,G=setup 畫布 x/SX,R(idx0)=y/SY(雙線性內插下仍平滑)


def code_rgb(vis, x0, y0, h, w):
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w]
    out = np.zeros((h, w, 3), np.uint8)
    out[:, :, 2] = np.where(vis, 255, 0)
    out[:, :, 1] = np.clip(np.round(xx / SX), 0, 255)
    out[:, :, 0] = np.clip(np.round(yy / SY), 0, 255)
    return out


def make_code(a):
    order = order_of(a.setup_fr)
    top = top_map(a.setup_fr, 'setup', order)
    if os.path.exists(a.out_layers):
        shutil.rmtree(a.out_layers)
    shutil.copytree(a.layers, a.out_layers)
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    stat = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in order:
            continue
        i = order.index(sid)
        f = os.path.join(a.out_layers, p['file'])
        im = cv2.imread(f, -1)
        x0, y0 = p['offset']; h, w = im.shape[:2]
        vis = np.zeros((h, w), bool)
        ys, xs = slice(max(0, y0), min(top.shape[0], y0 + h)), slice(max(0, x0), min(top.shape[1], x0 + w))
        vis[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = top[ys, xs] == i
        im[:, :, :3] = code_rgb(vis, x0, y0, h, w)
        cv2.imwrite(f, im)
        stat[sid] = {'V': int((vis & (im[:, :, 3] > 0)).sum()), 'H': int((~vis & (im[:, :, 3] > 0)).sum())}
    rf = cv2.imread(a.rest_fg, -1)
    rest_idx = [i for i, s in enumerate(order) if s.startswith('rest_')]
    rv = np.isin(top, rest_idx)
    rf[:, :, :3] = code_rgb(rv, 0, 0, *rv.shape)
    cv2.imwrite(a.out_rest_fg, rf)
    stat['rest_fg'] = {'V': int((rv & (rf[:, :, 3] > 0)).sum()), 'H': int((~rv & (rf[:, :, 3] > 0)).sum())}
    print(json.dumps(stat))


def frame_flags(real, code, prefix, order, thr):
    T = None
    for s in order:
        fr_ = os.path.join(real, 'slots', f'{prefix}_{s}.png')
        fc_ = os.path.join(code, 'slots', f'{prefix}_{s}.png')
        if not os.path.exists(fr_):
            continue
        ri = cv2.imread(fr_, -1); ci = cv2.imread(fc_, -1)
        if T is None:
            sh = ri.shape[:2]
            T = {'rgb': np.zeros(sh + (3,), np.int16), 'H': np.zeros(sh, bool), 'idx': np.full(sh, -1, np.int16),
                 'best': np.full(sh, -1, np.int16), 'lrgb': np.zeros(sh + (3,), np.int16), 'any': np.zeros(sh, bool),
                 'org': np.zeros(sh + (2,), np.float32), 'lorg': np.zeros(sh + (2,), np.float32)}
        op = ri[:, :, 3] >= 250
        isV = ci[:, :, 2] >= 128
        org = np.dstack([ci[:, :, 1] * SX, ci[:, :, 0] * SY]).astype(np.float32)   # 該件此像素的 setup 畫布座標
        # 現 top 若是 V 且不透明 → 成為候選下層 L(保留最上的一個 V 件:最接近 T 的被蓋內容)
        prevV = (T['idx'] >= 0) & ~T['H']
        newL = op & prevV
        T['lrgb'] = np.where(newL[..., None], T['rgb'], T['lrgb'])
        T['best'] = np.where(newL, T['idx'], T['best'])
        T['lorg'] = np.where(newL[..., None], T['org'], T['lorg'])
        T['org'] = np.where(op[..., None], org, T['org'])
        T['any'] |= newL
        T['rgb'] = np.where(op[..., None], ri[:, :, :3].astype(np.int16), T['rgb'])
        T['H'] = np.where(op, ~isV & (ci[:, :, 3] >= 128), T['H'])
        T['idx'] = np.where(op, order.index(s), T['idx'])
    d = np.abs(T['rgb'] - T['lrgb']).max(2)
    m = (T['H'] & T['any'] & (d > thr)).astype(np.uint8)
    m = cv2.medianBlur(m * 255, 3) > 0
    return m, T


def blobs(m, T, order, min_area):
    n, lab, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    out = []
    for i in range(1, n):
        a = int(st[i, cv2.CC_STAT_AREA])
        if a < min_area:
            continue
        sel = lab == i
        t = T['idx'][sel]; l = T['best'][sel]
        rel = np.linalg.norm(T['org'][sel] - T['lorg'][sel], axis=1)   # 上層 T 與下層 L 在此像素的相對位移(setup 座標差)
        dt = cv2.distanceTransform(np.pad(sel, 1).astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1]
        thick = float(2 * dt.max())
        tv, tc = np.unique(t, return_counts=True); lv, lc = np.unique(l[l >= 0], return_counts=True)
        out.append({'area': a, 'bbox': [int(v) for v in st[i, :4]], 'top': order[int(tv[tc.argmax()])],
                    'under': order[int(lv[lc.argmax()])] if len(lv) else None,
                    'thick': round(thick, 1), 'rel': round(float(np.median(rel)), 1),
                    'excess': round(thick - float(np.median(rel)), 1)})
    return sorted(out, key=lambda b: -b['area'])


def blobs_lab(lab, n, T, order):
    """chunk398:每個連通塊(不設 min_area)的 thick/rel/excess,同 blobs()。"""
    out = {}
    for i in range(1, n):
        sel = lab == i
        rel = np.linalg.norm(T['org'][sel] - T['lorg'][sel], axis=1)
        dt = cv2.distanceTransform(np.pad(sel, 1).astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1]
        thick = float(2 * dt.max()); out[i] = {'excess': thick - float(np.median(rel))}
    return out


def evaluate(a):
    order = order_of(a.real)
    frames = sorted(os.path.basename(f)[:3] for f in glob.glob(os.path.join(a.real, 'f[0-9][0-9].png')))
    res = {}
    ms = {}; Tc = {}; Tfull = {}
    ref_order = order_of(a.ref[0]) if a.ref else []
    for pf in ['setup'] + frames:
        m, T = frame_flags(a.real, a.code, pf, order, a.thr)
        ms[pf] = m; Tc[pf] = {'best': T['best'], 'idx': T['idx']}; Tfull[pf] = T
        bl = blobs(m, T, order, a.min_area)
        wt = [b for b in bl if b['excess'] > a.tol]
        res[pf] = {'n': len(bl), 'px': int(sum(b['area'] for b in bl)), 'max': bl[0]['area'] if bl else 0,
                   'n_wt': len(wt), 'wt_px': int(sum(b['area'] for b in wt)), 'blobs': (wt + [b for b in bl if b not in wt])[:6]}
    if a.ref:
        for pf in frames:
            mr, _ = frame_flags(a.ref[0], a.ref[1], pf, order, a.thr)
            new = ms[pf] & ~cv2.dilate(mr.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            n, lab, st, _ = cv2.connectedComponentsWithStats(new.astype(np.uint8), connectivity=8)
            res[pf]['new_max_raw'] = int(st[1:, cv2.CC_STAT_AREA].max()) if n > 1 else 0
            # chunk397:下層 L 是 REF 沒有的新件(新增底墊,例 pocket_under)→ 上層像素本身沒變、只是底下多了 V,
            # 舊版會把「原本蓋在透明上的 H」算成新旗標(袖|裙|腿口袋底墊 Arm 58px,excess −1 位移帶)。這類不計;raw 保留。
            newslots = [i for i, sl in enumerate(order) if sl not in ref_order]
            if newslots:
                new &= ~np.isin(Tc[pf]['best'], newslots)
                # 新件自身 H 當 top、且 REF 同像素非不透明(α<250)= 補原本的洞,不是蓋住原可見內容
                rf = cv2.imread(os.path.join(a.ref[0], f'{pf}.png'), -1)
                if rf is not None and rf.ndim == 3 and rf.shape[2] == 4:
                    new &= ~(np.isin(Tc[pf]['idx'], newslots) & (rf[:, :, 3] < 250))   # 250 = frame_flags 的不透明門檻(REF 邊緣 α 247–249 時新件 H 被當 top,顯示差 ≤2)
                    # 顯示與 REF 同(α 與 RGB 差 ≤3)= 只是底下多了新件改變了 H/V 堆疊判讀,畫面沒變 → 不可能是視覺回歸(Tail_Swish f23 tails 邊 α247 1px)
                    cu = cv2.imread(os.path.join(a.real, f'{pf}.png'), -1)
                    if cu is not None and cu.shape == rf.shape:
                        new &= ~(np.abs(cu.astype(np.int16) - rf.astype(np.int16)).max(2) <= 3)
            if a.ref_excess and new.any():
                # chunk398:新增旗標像素只在其所屬 B 旗標塊為 wrong-top(excess > tol,AC1m 自身定義)時計;
                # 位移帶(thick ≤ rel + tol,件相對移動自然露出)只是延伸件在動作中滑過下層,與 AC1m 絕對閘同判準。
                n2, lab2, st2, _ = cv2.connectedComponentsWithStats(ms[pf].astype(np.uint8), connectivity=8)
                bl2 = blobs_lab(lab2, n2, Tfull[pf], order)
                keep = np.zeros(n2, bool)
                for i, b in bl2.items(): keep[i] = b['excess'] > a.tol
                res[pf]['new_band_px'] = int((new & ~keep[lab2]).sum())
                new &= keep[lab2]
            n, lab, st, _ = cv2.connectedComponentsWithStats(new.astype(np.uint8), connectivity=8)
            res[pf]['new_max'] = int(st[1:, cv2.CC_STAT_AREA].max()) if n > 1 else 0
    mx = max(res[f]['max'] for f in frames)
    nwt = max(res[f]['n_wt'] for f in frames)
    r = {'AC1m': nwt <= a.gate, 'gate': a.gate, 'tol': a.tol, 'n_wt_max': nwt, 'setup_n_wt': res['setup']['n_wt'],
         'wt_px_sum': sum(res[f]['wt_px'] for f in frames), 'thr': a.thr, 'min_area': a.min_area,
         'setup_max': res['setup']['max'], 'motion_max': mx, 'motion_px_sum': sum(res[f]['px'] for f in frames),
         'worst': max(frames, key=lambda f: res[f]['max']), 'frames': res}
    if a.ref:
        r['new_max'] = max(res[f]['new_max'] for f in frames)
        r['new_max_raw'] = max(res[f]['new_max_raw'] for f in frames)
        r['AC1m_r'] = r['new_max'] <= a.gate
    if a.png:
        w = r['worst']
        im = cv2.imread(os.path.join(a.real, f'{w}.png'), -1)
        vis = im[:, :, :3].copy(); vis[ms[w]] = (255, 0, 255)
        cv2.imwrite(a.png, np.hstack([im[:, :, :3], vis]))
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != 'frames'} | {'worst_blobs': res[r['worst']]['blobs'][:3]}))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    m = sp.add_parser('make-code')
    for k in ['layers', 'rest_fg', 'setup_fr', 'out_layers', 'out_rest_fg']:
        m.add_argument(k)
    e = sp.add_parser('eval')
    e.add_argument('real'); e.add_argument('code')
    e.add_argument('--thr', type=int, default=40); e.add_argument('--min-area', type=int, default=20)
    e.add_argument('--gate', type=int, default=0)
    e.add_argument('--ref-excess', action='store_true', help='chunk398:AC1m_r 新旗標只計 excess>tol 的塊(位移帶不計);new_max_raw 保留')
    e.add_argument('--tol', type=float, default=4.0, help='塊厚 − 相對位移 > tol 才算 wrong-top(否則 = 位移帶,件相對移動自然露出)')
    e.add_argument('--ref', nargs=2); e.add_argument('--json'); e.add_argument('--png')
    a = ap.parse_args()
    make_code(a) if a.cmd == 'make-code' else evaluate(a)


if __name__ == '__main__':
    main()
