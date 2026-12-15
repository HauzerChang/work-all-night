"""S4 chunk372 AC3p:AC3s 接縫元件分類 —「setup 背景口袋隨部件視差變寬」vs「部件間真裂縫」。
重現 s4_rig_eval.py 的 AC3s 接縫遮罩(inner&close9 透明 − 各 slot 自身天然縫 − 深度≤5 凹角),對每個元件算:
  conn  = 元件(在本幀透明像素內 flood)是否連到 setup 合成的透明像素(setup 背景口袋/外部)
  dbg   = 元件像素在 setup 合成中到最近透明像素的距離中位數
pocket := conn 且 dbg ≤ --n(預設 14)且元件 ≤ --max-pocket px(預設 100;口袋變寬過大仍算缺陷)。AC3p = 扣掉 pocket 元件後每幀 ≤60 且最大 <25(同 AC3s 門檻)。
--synth slot:dx,dy[;slot:dx,dy...] :合成正對照 —— 把 slots/f??_<slot>.png 平移後重組 alpha(只影響 alpha 判定),量被抓到的比例。
python tools/mesh_gen/s4_seam_pocket.py <fr_dir> [--n 14] [--json out] [--png out] [--synth hand_left:3,0] [--frames 0,6]"""
import argparse, glob, json, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('d'); ap.add_argument('--n', type=float, default=14.0); ap.add_argument('--max-pocket', type=int, default=100)
ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--synth'); ap.add_argument('--frames')
# chunk419 (f2b):--ref + --fp-src 宣告「移除碎屑」件 → s4_fp_zone 驗歸因(足跡外合成 α 不變);valid 時
#   core_fp = core ∖ fp ∩ core_REF(足跡外 α 不變 → 足跡外新 core 只可能來自移除造成的元件合併/天然縫縮小 = 歸因於移除)
#   失效(或未給)→ 原判。raw 判定留 raw_AC3p / 每幀 core_raw。
ap.add_argument('--ref'); ap.add_argument('--fp-src', default=''); ap.add_argument('--fp-max', type=int, default=600)
a = ap.parse_args(); d = a.d.rstrip('/')
K9 = np.ones((9, 9), np.uint8); DEPTH = 5.0
su = cv2.imread(d + '/setup.png', -1); sa = su[:, :, 3] >= 128
inner = cv2.erode(sa.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; inner[888:, :] = False
st_tr = ~sa; st_tr[888:, :] = False                     # setup 透明(含外部背景與內部口袋)
dbg_map = cv2.distanceTransform((~st_tr).astype(np.uint8), cv2.DIST_L2, 3)
nfr = len(glob.glob(d + '/f[0-9][0-9].png') + glob.glob(d + '/f[0-9][0-9][0-9].png')); frames = range(nfr) if not a.frames else [int(x) for x in a.frames.split(',')]  # chunk403:含 f100+(8× 密幀舊版靜默截斷)
syn = {}
if a.synth:
    for t in a.synth.split(';'):
        s, v = t.split(':'); syn[s] = tuple(int(x) for x in v.split(','))
def shift(al, dx, dy):
    return cv2.warpAffine(al, np.float32([[1, 0, dx], [0, 1, dy]]), (al.shape[1], al.shape[0]), flags=cv2.INTER_NEAREST)
def classify(d, fi, syn):
    sl = sorted(glob.glob(f'{d}/slots/f{fi:02d}_*.png')); f = cv2.imread(f'{d}/f{fi:02d}.png', -1)
    if syn:   # 重組合成 alpha(over:a = 1-Π(1-a_i))
        T = np.ones(f.shape[:2], np.float32); SA = []
        for q in sl:
            nm = q.split(f'f{fi:02d}_')[1][:-4]; al = cv2.imread(q, -1)[:, :, 3]
            if nm in syn: al = shift(al, *syn[nm])
            T *= 1 - al / 255.; SA.append(al)
        fa = ((1 - T) * 255 + 0.5 >= 128).astype(np.uint8)
    else:
        fa = (f[:, :, 3] >= 128).astype(np.uint8); SA = [cv2.imread(q, -1)[:, :, 3] for q in sl]
    closed = cv2.morphologyEx(fa, cv2.MORPH_CLOSE, K9) > 0
    hm = inner & closed & (fa == 0); nat = np.zeros_like(hm)
    for al in SA:
        qa = (al >= 128).astype(np.uint8); nat |= (cv2.morphologyEx(qa, cv2.MORPH_CLOSE, K9) > 0) & (qa == 0)
    sm = hm & ~nat; dep = cv2.distanceTransform(closed.astype(np.uint8), cv2.DIST_L2, 3)
    n2, lab2, _, _ = cv2.connectedComponentsWithStats(sm.astype(np.uint8))
    for k in range(1, n2):
        if dep[lab2 == k].max() <= DEPTH: sm[lab2 == k] = False
    # 本幀透明連通(8 連通)→ 元件所在透明區是否含 setup 透明像素
    trans = (fa == 0); trans[888:, :] = False
    nt, labt = cv2.connectedComponents(trans.astype(np.uint8), connectivity=8)
    has_setup_tr = np.zeros(nt, bool); has_setup_tr[np.unique(labt[trans & st_tr])] = True
    n2, lab2, st2, cen2 = cv2.connectedComponentsWithStats(sm.astype(np.uint8))
    comps = []; core = np.zeros_like(sm)
    for k in range(1, n2):
        m = lab2 == k; ids = np.unique(labt[m]); conn = bool(has_setup_tr[ids].any())
        dbg = float(np.median(dbg_map[m])); pocket = conn and dbg <= a.n and int(st2[k, 4]) <= a.max_pocket
        comps.append({'px': int(st2[k, 4]), 'cx': int(cen2[k, 0]), 'cy': int(cen2[k, 1]), 'conn': conn, 'dbg': round(dbg, 1), 'pocket': pocket})
        if not pocket: core |= m
    return sm, core, comps, fa
def cmax(m):
    nc, _, stc, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); return int(stc[1:, 4].max()) if nc > 1 else 0
FPZ = None
if a.ref and a.fp_src:
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s4_fp_zone
    FPZ = s4_fp_zone.footprint(a.ref.rstrip('/'), d, a.fp_src, fp_max=a.fp_max)
rep = {'n': a.n, 'frames': []}; vis = None
for fi in frames:
    sm, core, comps, fa = classify(d, fi, syn)
    rec = {'f': fi, 'seam': int(sm.sum()), 'core': int(core.sum()), 'core_max': cmax(core), 'comps': sorted(comps, key=lambda c: -c['px'])}
    if FPZ is not None:
        rec['core_raw'], rec['core_max_raw'] = rec['core'], rec['core_max']
        if FPZ['valid']:
            _, rcore, _, _ = classify(a.ref.rstrip('/'), fi, {})
            core = core & ~FPZ['masks'][f'f{fi:02d}'] & rcore
            rec['core'], rec['core_max'] = int(core.sum()), cmax(core)
            if rec['core_max'] < rec['core_max_raw']:   # comps 也標 fp(dense_gate 取第一個非 pocket 元件當位置)
                for c in rec['comps']:
                    if not c['pocket'] and not core[c['cy'], c['cx']]: c['fp'] = True
    rep['frames'].append(rec)
    if a.png and (vis is None or rec['seam'] > vis[0]): vis = (rec['seam'], fi, sm.copy(), core.copy(), fa)
rep['seam_sum'] = sum(r['seam'] for r in rep['frames']); rep['core_sum'] = sum(r['core'] for r in rep['frames'])
rep['AC3s'] = all(r['seam'] <= 60 and max([c['px'] for c in r['comps']] or [0]) < 25 for r in rep['frames'])
rep['AC3p'] = all(r['core'] <= 60 and r['core_max'] < 25 for r in rep['frames'])
if FPZ is not None:
    rep['fp'] = dict(s4_fp_zone.public(FPZ), raw_AC3p=all(r['core_raw'] <= 60 and r['core_max_raw'] < 25 for r in rep['frames']),
                     raw_core_sum=sum(r['core_raw'] for r in rep['frames']))
if a.png and vis:
    _, fi, sm, core, fa = vis; img = cv2.imread(f'{d}/f{fi:02d}.png', -1); al = img[:, :, 3:] / 255.
    out = (img[:, :, :3] * al + np.array([60, 160, 60]) * (1 - al)).astype(np.uint8)
    out[sm & ~core] = (255, 200, 0); out[core] = (255, 0, 255); cv2.imwrite(a.png, out)
if a.json: json.dump(rep, open(a.json, 'w'), indent=1)
print(json.dumps({'AC3s': rep['AC3s'], 'AC3p': rep['AC3p'], 'seam_sum': rep['seam_sum'], 'core_sum': rep['core_sum'],
                  'core_per_frame': [r['core'] for r in rep['frames']], **({'fp': rep['fp']} if 'fp' in rep else {})}))
