#!/usr/bin/env python3
"""chunk381 (f) 曝光補料普查 + AC5x「擬態補料」閘。

隱藏補料(H:setup 時被上層件蓋住的像素)在動作中露出時,內容應延續「本件」質感。常見錯誤:補料直接取原圖
(= 上層蓋件的顏色),露出時看起來像蓋件的殘影黏在本件上(例:boot_right 在 sash_train 下補成 sash 色)。

python tools/mesh_gen/s4_exposure_census.py <layers> <src.png> <work> [--anims Idle,Head_Tilt,Arm_Sway,Tail_Swish]
        [--slots a,b] [--json out.json] [--png out.png] [--mask-dir dir]
  work = all4 的 <W>/<tag>(含 <anim>/spine、<anim>/verts_all.json、<anim>/fr)。
每件:曝光 = s4_exposed_hidden(四動畫 count 加總,draw order 上層遮擋);H = α≥128 且 setup 渲染時 draw order 上層件 α≥128 蓋住(不用 manifest z)。對每個 H 像素(Lab):
  own = 本件 V 像素(α≥128 且非 hidden)的遮罩高斯均值(σ=6;權重不足處退 σ=18);cov = 原圖色(setup 蓋件)。
  mimic = d_own > 25 且 d_cov < 12 且 d_own − d_cov > 15  —— 像蓋件、不像自己。
報告每件 hidden / exposed / exposed 幀數和 / mimic 曝光像素 / mimic 最大連通塊 / mimic 曝光加權(Σcount)。
--sheer(預設 sleeve_left 紗袖)蓋住處不算擬態(原圖 = 透出的本件)。
AC5x:每件 mimic 曝光最大塊 ≤ gate(預設 40px)。--fallback ring(chunk393):ok=False 的深 H 不再略過(見 knowledge/s4-mimic-depth-audit.md)。--mask-dir 輸出每件 mimic∩exposed 遮罩(全畫布 png)供修補。
"""
import argparse, json, os, subprocess, sys, tempfile
import cv2, numpy as np

W0, H0 = 460, 898
HERE = os.path.dirname(os.path.abspath(__file__))


def exposure(layers, work, anims, slot, tmp):
    cnt = None; hid = None
    for an in anims:
        d = os.path.join(work, an); out = os.path.join(tmp, f'{slot}_{an}.npz')
        subprocess.run([sys.executable, os.path.join(HERE, 's4_exposed_hidden.py'), layers, os.path.join(d, 'spine'),
                        os.path.join(d, 'verts_all.json'), os.path.join(d, 'fr'), '--slot', slot, '--out', out],
                       check=True, stdout=subprocess.DEVNULL)
        z = np.load(out)
        cnt = z['count'].copy() if cnt is None else cnt + z['count']
    # H 依 setup 渲染 draw order 判(manifest z 與 spine draw order 不一致:sleeve_left 在 hair_main 之上)
    fr = os.path.join(work, anims[0], 'fr'); sk = json.load(open(os.path.join(work, anims[0], 'spine', 'jiuwei.json')))
    order = [s['name'] for s in sk['slots']]; front = np.zeros((H0, W0), bool)
    for n in order[order.index(slot) + 1:]:
        im = cv2.imread(os.path.join(fr, 'slots', f'setup_{n}.png'), -1)
        if im is not None:
            front |= im[:, :, 3] >= 128
    return front, cnt


def sheer_cover(work, anim, slot, sheer):
    """setup 時蓋住本件、且屬 sheer(半透明畫風件,如紗袖 sleeve_left:α=255 但畫面透出底下毛)的像素。"""
    fr = os.path.join(work, anim, 'fr'); order = [s['name'] for s in json.load(open(os.path.join(work, anim, 'spine', 'jiuwei.json')))['slots']]
    top = np.full((H0, W0), -1, np.int16)
    for i, n in enumerate(order):
        im = cv2.imread(os.path.join(fr, 'slots', f'setup_{n}.png'), -1)
        if im is not None:
            top[im[:, :, 3] >= 128] = i
    return np.isin(top, [order.index(n) for n in sheer if n in order and n != slot])


def lab(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)


def own_ref(L, V):
    out = np.zeros_like(L); wsum = np.zeros(V.shape, np.float32)
    for s in (6, 18):
        w = cv2.GaussianBlur(V.astype(np.float32), (0, 0), s)
        m = np.dstack([cv2.GaussianBlur(L[:, :, c] * V, (0, 0), s) for c in range(3)]) / np.maximum(w, 1e-6)[..., None]
        take = (wsum < 0.02) & (w >= 0.02)
        out[take] = m[take]; wsum[take] = w[take]
    return out, wsum >= 0.02


def analyse(a):
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    src = lab(cv2.imread(a.src))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    tmp = tempfile.mkdtemp()
    res = {}; vis = cv2.imread(a.src).copy()
    for p in man['parts']:
        sid = p['id']
        if sid not in slots:
            continue
        im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
        C = np.zeros((H0, W0, 4), np.uint8); C[y:y + h, x:x + w] = im
        front, cnt = exposure(a.layers, a.work, a.anims, sid, tmp)
        al = C[:, :, 3] >= 128
        hid = al & front; cnt = cnt * hid
        V = al & ~hid
        L = lab(np.ascontiguousarray(C[:, :, :3]))
        ref, ok = own_ref(L, V)
        d_own = np.linalg.norm(L - ref, axis=2); d_cov = np.linalg.norm(L - src, axis=2)
        noref = hid & ~ok; n_noref_exp = int((noref & (cnt > 0)).sum())
        if a.fallback == 'ring' and noref.any():
            # chunk393 (u):高斯參照權重不足(離 V >~50px)的 H 舊版靜默略過 → 改用 ring 色域距離(色距最近本件 V,s4_weird_fill.dring)
            from s4_weird_fill import dring
            d_own[noref] = dring(L, V, noref)[noref]; ok = ok | noref
        sh = sheer_cover(a.work, a.anims[0], sid, a.sheer) if a.sheer else np.zeros_like(hid)
        mim_sheer = hid & ok & sh & (d_own > a.own) & (d_cov < a.cov) & (d_own - d_cov > a.margin)
        mim = hid & ok & ~sh & (d_own > a.own) & (d_cov < a.cov) & (d_own - d_cov > a.margin)
        ex = cnt > 0
        me = mim & ex
        me_c = cv2.morphologyEx(me.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, lab_, st, _ = cv2.connectedComponentsWithStats(me_c, connectivity=8)
        big = int(st[1:, cv2.CC_STAT_AREA].max()) if n > 1 else 0
        bi = int(st[1:, cv2.CC_STAT_AREA].argmax()) + 1 if n > 1 else 0
        r = {'hidden': int(hid.sum()), 'exposed': int(ex.sum()), 'exp_frames': int(cnt.sum()),
             'mimic': int(mim.sum()), 'mimic_exp': int(me.sum()), 'mimic_exp_w': int(cnt[me].sum()),
             'mimic_sheer_exp': int((mim_sheer & (cnt > 0)).sum()), 'mimic_max_blob': big, 'blob_bbox': [int(v) for v in st[bi, :4]] if bi else None,
             'noref_exp': n_noref_exp, 'd_own_exp_med': round(float(np.median(d_own[ex])), 1) if ex.any() else None}
        res[sid] = r
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), (lab_ > 0).astype(np.uint8) * 255 if n > 1 else me_c * 0)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_all.png'), mim.astype(np.uint8) * 255)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_H.png'), hid.astype(np.uint8) * 255)
        vis[ex & ~me] = (vis[ex & ~me] * 0.5 + np.array([0, 128, 0])).astype(np.uint8)
        vis[me] = (255, 0, 255)
    worst = max(res, key=lambda k: res[k]['mimic_max_blob'])
    out = {'AC5x': all(r['mimic_max_blob'] <= a.gate for r in res.values()), 'gate': a.gate,
           'worst': worst, 'worst_blob': res[worst]['mimic_max_blob'],
           'sum_mimic_exp': sum(r['mimic_exp'] for r in res.values()),
           'sum_mimic_exp_w': sum(r['mimic_exp_w'] for r in res.values()), 'fallback': a.fallback,
           'sum_noref_exp': sum(r['noref_exp'] for r in res.values()), 'slots': res}
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    if a.png:
        cv2.imwrite(a.png, np.hstack([cv2.imread(a.src), vis]))
    print(json.dumps({k: v for k, v in out.items() if k != 'slots'}))
    for k, r in sorted(res.items(), key=lambda kv: -kv[1]['mimic_exp_w']):
        print(f"  {k:16s} hid {r['hidden']:6d} exp {r['exposed']:6d} expF {r['exp_frames']:7d} mimic {r['mimic']:5d} "
              f"mimic_exp {r['mimic_exp']:5d} w {r['mimic_exp_w']:6d} blob {r['mimic_max_blob']:4d} {r['blob_bbox']} d_own_med {r['d_own_exp_med']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('src'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--slots'); ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir')
    ap.add_argument('--own', type=float, default=25); ap.add_argument('--cov', type=float, default=12)
    ap.add_argument('--sheer', default='sleeve_left', type=lambda s: [x for x in s.split(',') if x],
                    help='半透明畫風蓋件:被它蓋住處原圖 = 透出的本件 → 取原圖色合理,不算擬態(另報 mimic_sheer_exp)')
    ap.add_argument('--margin', type=float, default=15); ap.add_argument('--gate', type=int, default=40)
    ap.add_argument('--fallback', default='none', choices=['none', 'ring'],
                    help='chunk393:無高斯參照(ok=False)的 H:none=略過(舊);ring=用 ring 色域最近色距當 d_own(深處擬態召回 0→1.0)')
    analyse(ap.parse_args())


if __name__ == '__main__':
    main()
