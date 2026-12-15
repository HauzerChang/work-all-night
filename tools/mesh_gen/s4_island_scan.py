#!/usr/bin/env python3
"""chunk416 (i9):全件「異件小島」掃描 —— 把 s4_speck_contrast(只對 hair_main 單島)推廣到每一件的每個非最大連通塊。
三步:
  census: python s4_island_scan.py census <layers> --json C [--max-px 400]
          每件 α≥128 8 連通;非最大塊、≤max-px → 列 size / 距主體 dist / setup 前件遮蓋比 cov(draw order 取自 --spine jiuwei.json)
  tag   : python s4_island_scan.py tag <layers> <out_layers> --census C
          島像素 RGB → (B=30+9k, G=0, R=0)(k = 件內序號 1..24;α 不動)→ 用 quick_ac5t.sh 渲染成 tag q
  dyn   : python s4_island_scan.py dyn <base_q> <tag_q> --census C --json OUT
          每動畫每幀:件 slot 圖 tag≠base(>6)且 α≥128 → 解碼 k;
            exp   = 前件合成 α<0.5 的島像素(曝光)  · flo = 曝光且底下件合成 α<0.5(懸浮在背景上 → 413 型碎屑)
            dE    = 曝光島像素 vs 7×7 外環中位數 Lab ΔE(base 合成幀;同 s4_speck_contrast.speck)
          score = Σ_frames exp_px·dE(曝光加權可見度),依 score 排序。
  clear : python s4_island_scan.py clear <layers> <out> --census C --keys part:k,...   清島 α(+同連通 AA 環)
  shade : python s4_island_scan.py shade <layers> <out> --census C --keys part:k:0.6,...  島 RGB ×(1-shade),α 不動
          (chunk417:底墊件「暗口袋塞子」不能清 α(口袋變大)→ 壓暗降對比;hair_under3b#1 dE 25.6→4.8,0.45/0.75 → 7.9/8.3 = U 形)
"""
import argparse, glob, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('a1'); ap.add_argument('a2', nargs='?')
ap.add_argument('--json'); ap.add_argument('--census'); ap.add_argument('--max-px', type=int, default=400)
ap.add_argument('--spine', default='/tmp/q/hc/Idle/spine/jiuwei.json'); ap.add_argument('--parts', default='')
ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish'); ap.add_argument('--keys', default='', help='clear:part:k,...')
a = ap.parse_args()
H0, W0 = 898, 460
def lab(im):
    al = im[..., 3:] / 255.; rgb = (im[..., :3] * al + np.array([17, 6, 5]) * (1 - al)).astype(np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_BGR2Lab).astype(float) * [100 / 255, 1, 1] - [0, 128, 128]
def ringE(L, fp):
    k = fp.astype(np.uint8); ring = (cv2.dilate(k, np.ones((7, 7))) > 0) & ~(cv2.dilate(k, np.ones((3, 3))) > 0)
    return float(np.linalg.norm(L[fp] - np.median(L[ring], 0), axis=1).mean())
if a.mode == 'census':
    M = json.load(open(os.path.join(a.a1, 'manifest.json'))); man = {p['id']: p for p in M['parts']}
    DO = [s['name'] for s in json.load(open(a.spine))['slots']]
    canv = {}
    for pid, p in man.items():
        im = cv2.imread(os.path.join(a.a1, p['file']), -1); ox, oy = p['offset']; c = np.zeros((H0, W0)); h, w = im.shape[:2]
        c[oy:oy + h, ox:ox + w] = im[:h, :w, 3] / 255.; canv[pid] = c
    out = []
    for pid in [d for d in DO if d in man]:
        if a.parts and pid not in a.parts.split(','): continue
        p = man[pid]; im = cv2.imread(os.path.join(a.a1, p['file']), -1); ox, oy = p['offset']
        n, lb, st, _ = cv2.connectedComponentsWithStats((im[..., 3] >= 128).astype(np.uint8), connectivity=8)
        if n <= 2: continue
        big = 1 + int(np.argmax(st[1:, 4])); dt = cv2.distanceTransform((lb != big).astype(np.uint8), cv2.DIST_L2, 3)
        FA = np.zeros((H0, W0))
        for q in DO[DO.index(pid) + 1:]:
            if q in canv: FA = canv[q] + FA * (1 - canv[q])
        isl = []
        for i in range(1, n):
            if i == big or st[i, 4] > a.max_px: continue
            ys, xs = np.nonzero(lb == i)
            isl.append(dict(lbl=i, size=int(st[i, 4]), bbox=[int(st[i, 0] + ox), int(st[i, 1] + oy), int(st[i, 2]), int(st[i, 3])],
                            dist=round(float(dt[ys, xs].min()), 1), cov=round(float((FA[ys + oy, xs + ox] >= .5).mean()), 2)))
        isl.sort(key=lambda d: -d['size']); isl = isl[:24]
        for k, d in enumerate(isl): d['k'] = k + 1
        if isl: out.append(dict(part=pid, n_islands=len(isl), islands=isl)); print(pid, len(isl), [(d['size'], d['dist'], d['cov']) for d in isl[:8]])
    json.dump(out, open(a.json, 'w'), indent=1); raise SystemExit
C = json.load(open(a.census))
if a.mode == 'tag':
    shutil.rmtree(a.a2, ignore_errors=True); shutil.copytree(a.a1, a.a2); man = {p['id']: p for p in json.load(open(os.path.join(a.a2, 'manifest.json')))['parts']}
    for e in C:
        p = man[e['part']]; f = os.path.join(a.a2, p['file']); im = cv2.imread(f, -1)
        _, lb = cv2.connectedComponents((im[..., 3] >= 128).astype(np.uint8), connectivity=8)
        for d in e['islands']:
            m = lb == d['lbl']; assert m.sum() == d['size']; im[m, 0] = 30 + 9 * d['k']; im[m, 1] = 0; im[m, 2] = 0
        cv2.imwrite(f, im)
    print('tagged', sum(len(e['islands']) for e in C), 'islands in', len(C), 'parts'); raise SystemExit
if a.mode == 'clear':  # chunk416:清指定島 α(含相鄰 AA 環 α<128)→ <out_layers>
    shutil.rmtree(a.a2, ignore_errors=True); shutil.copytree(a.a1, a.a2); man = {p['id']: p for p in json.load(open(os.path.join(a.a2, 'manifest.json')))['parts']}
    ks = {}; [ks.setdefault(k.split(':')[0], []).append(int(k.split(':')[1])) for k in a.keys.split(',') if k]
    for e in C:
        if e['part'] not in ks: continue
        p = man[e['part']]; f = os.path.join(a.a2, p['file']); im = cv2.imread(f, -1)
        _, lb = cv2.connectedComponents((im[..., 3] >= 128).astype(np.uint8), connectivity=8); m = np.zeros(lb.shape, bool)
        for d in e['islands']:
            if d['k'] in ks[e['part']]: assert (lb == d['lbl']).sum() == d['size']; m |= lb == d['lbl']
        ring = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (im[..., 3] < 128) & (im[..., 3] > 0)
        lb2 = cv2.connectedComponents((im[..., 3] > 0).astype(np.uint8), connectivity=8)[1]  # 只清與島同 α>0 連通塊的 AA 環
        ring &= np.isin(lb2, np.unique(lb2[m])); im[m | ring] = 0; cv2.imwrite(f, im); print('cleared', e['part'], ks[e['part']], int(m.sum()), '+ring', int(ring.sum()))
    raise SystemExit
if a.mode == 'shade':  # chunk417 (i9b):指定島 RGB 乘 (1-shade)(α 不動;給「件內暗口袋塞子」降對比用)。--keys part:k:shade,...
    shutil.rmtree(a.a2, ignore_errors=True); shutil.copytree(a.a1, a.a2); man = {p['id']: p for p in json.load(open(os.path.join(a.a2, 'manifest.json')))['parts']}
    ks = {}; [ks.setdefault(k.split(':')[0], {}).__setitem__(int(k.split(':')[1]), float(k.split(':')[2])) for k in a.keys.split(',') if k]
    for e in C:
        if e['part'] not in ks: continue
        p = man[e['part']]; f = os.path.join(a.a2, p['file']); im = cv2.imread(f, -1)
        _, lb = cv2.connectedComponents((im[..., 3] >= 128).astype(np.uint8), connectivity=8)
        for d in e['islands']:
            if d['k'] in ks[e['part']]:
                m = lb == d['lbl']; assert m.sum() == d['size']; im[m, :3] = np.clip(im[m, :3] * (1 - ks[e['part']][d['k']]), 0, 255).astype(np.uint8)
                print('shaded', e['part'], d['k'], int(m.sum()), ks[e['part']][d['k']])
        cv2.imwrite(f, im)
    raise SystemExit
# dyn
bq, tq = a.a1, a.a2; res = {(e['part'], d['k']): dict(part=e['part'], k=d['k'], size=d['size'], bbox=d['bbox'], dist=d['dist'], cov=d['cov'], exp=0, flo=0, fp=0, score=0., dE=[], per={})
                         for e in C for d in e['islands']}
def comp(fd, f, names):
    Cc = np.zeros((H0, W0, 3)); A = np.zeros((H0, W0))
    for q in names:
        s = cv2.imread(os.path.join(fd, 'slots', f'{f}_{q}.png'), -1)
        if s is None: continue
        sa = s[..., 3:] / 255.; Cc = s[..., :3] * sa + Cc * (1 - sa); A = sa[..., 0] + A * (1 - sa[..., 0])
    return Cc, A
for A in a.anims.split(','):
    DO = [s['name'] for s in json.load(open(os.path.join(bq, A, 'spine', 'jiuwei.json')))['slots']]
    for fr in sorted(glob.glob(os.path.join(bq, A, 'fr', 'f[0-9][0-9].png'))):
        f = os.path.basename(fr)[:3]; L = lab(cv2.imread(fr, -1)); fd = os.path.join(bq, A, 'fr')
        SA = [(lambda s: s[..., 3] / 255. if s is not None else np.zeros((H0, W0)))(cv2.imread(os.path.join(fd, 'slots', f'{f}_{q}.png'), -1)) for q in DO]
        UAc = [np.zeros((H0, W0))]  # UAc[i] = 合成 α of DO[:i]
        for sa in SA: UAc.append(sa + UAc[-1] * (1 - sa))
        FAc = [np.zeros((H0, W0))]  # FAc[j] = 合成 α of DO[len-j:]
        for sa in SA[::-1]: FAc.append(FAc[-1] + sa * (1 - FAc[-1]))
        for e in C:
            P = e['part']; sb = cv2.imread(os.path.join(fd, 'slots', f'{f}_{P}.png'), -1); st = cv2.imread(os.path.join(tq, A, 'fr', 'slots', f'{f}_{P}.png'), -1)
            if sb is None or st is None: continue
            m = (np.abs(st.astype(int) - sb.astype(int))[..., :3].max(-1) > 6) & (st[..., 3] >= 128) & (st[..., 2] < 12) & (st[..., 1] < 12)
            if not m.any(): continue
            kk = np.rint((st[..., 0].astype(float) - 30) / 9).astype(int); i_ = DO.index(P)
            FA = FAc[len(DO) - i_ - 1]; UA = UAc[i_]
            for d in e['islands']:
                fp = m & (kk == d['k'])
                if not fp.any(): continue
                r = res[(P, d['k'])]; ex = fp & (FA < .5); r['fp'] += int(fp.sum()); r['exp'] += int(ex.sum()); r['flo'] += int((ex & (UA < .5)).sum())
                if ex.sum() >= 2:
                    e_ = ringE(L, ex); r['dE'].append(e_); r['score'] += e_ * int(ex.sum())
                    pa = r['per'].setdefault(A, [0, 0.]); pa[0] += int(ex.sum()); pa[1] = max(pa[1], round(e_, 1))
                    if int(ex.sum()) > r.get('best', [0])[0]: yy_, xx_ = np.nonzero(ex); r['best'] = [int(ex.sum()), A, f, round(e_, 1), int(yy_.mean()), int(xx_.mean())]
out = []
for r in res.values():
    r['dE'] = round(float(np.mean(r['dE'])), 1) if r['dE'] else None; r['score'] = round(r['score']); out.append(r)
out.sort(key=lambda r: -r['score'])
for r in out[:25]: print(r['part'], r['k'], 'size', r['size'], 'bbox', r['bbox'], 'dist', r['dist'], 'cov', r['cov'], 'fp', r['fp'], 'exp', r['exp'], 'flo', r['flo'], 'dE', r['dE'], 'score', r['score'])
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
