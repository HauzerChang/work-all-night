#!/usr/bin/env python3
"""chunk395 (x):小曝光細條(AC5b untiled)端到端注入覆蓋矩陣 —— 在「每件 untiled 曝光 U」的連通塊上注入條狀缺陷,
跑現有閘(只該件)看誰抓得到。缺陷:
  rim+/rim-:塊內 L ± δ(Lab L 0–100)= 補圖邊緣光暈 / 暗邊;flat:塊換均色(紋理消失);
  foreign:塊換「他件」可見中位色(擬態錯件,模擬遮擋件色漏進下層補料);blur:σ3 高斯(糊)。
python tools/mesh_gen/s4_untiled_inject.py <layers> <work> --slots a,b --blobs 2 --json out
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_untiled_step import small_tiles  # noqa: E402
ORIG = 'assets/jiuwei_yanlian_char_crop.png'


def gates(ly, work, ec, sid):
    G = {'AC5w': ['s4_weird_fill.py', ly, ORIG, work, '--exp-cache', ec], 'AC5x_ring': ['s4_exposure_census.py', ly, ORIG, work, '--fallback', 'ring'],
         'AC5p_knn': ['s4_flat_patch.py', ly, work, '--exp-cache', ec, '--fallback', 'knn'], 'AC5o': ['s4_tex_coh.py', ly, work, '--exp-cache', ec],
         'AC5L': ['s4_long_line.py', ly, work, '--exp-cache', ec], 'AC5b': ['s4_lp_step.py', ly, work, '--exp-cache', ec],
         'AC5v_t8': ['s4_veil_tint.py', ly, work, '--exp-cache', ec, '--tile', '8', '--min-tiles', '5']}
    out = {}
    for k, c in G.items():
        j = tempfile.mktemp(suffix='.json')
        subprocess.run([sys.executable, os.path.join(HERE, c[0])] + c[1:] + ['--slots', sid, '--json', j], capture_output=True)
        try:
            r = json.load(open(j)); s = r['slots'].get(sid, {})
            out[k] = {'ok': bool(r[k.split('_')[0] if k != 'AC5v_t8' else 'AC5v']), 'judged': sid in r['slots'], 'm': {q: s.get(q) for q in ('worst_blob', 'blob', 'max_group', 'mimic_exp', 'weird_exp', 'flat', 'low', 'lineH', 'block_tiles', 'Ht', 'tiles') if q in s}}
        except Exception as e:
            out[k] = {'ok': None, 'err': str(e)[:80]}
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--slots', required=True); ap.add_argument('--blobs', type=int, default=2); ap.add_argument('--minblob', type=int, default=41)
    ap.add_argument('--defects', default='rim+10,rim-10,rim+20,flat,foreign,blur'); ap.add_argument('--json')
    a = ap.parse_args(); ec = os.path.join(a.work, 'expc_ac5w')
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = {p['id']: p for p in man['parts']}
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims='Idle,Head_Tilt,Arm_Sway,Tail_Swish'.split(','), exp_cache=ec)
    res = {'base': {}, 'cases': []}
    # 他件色:每件 V 中位 BGR
    med = {}
    for p in man['parts']:
        if p['id'].startswith('hair_under'): continue
        C = wf.load_part(a.layers, p); al = C[:, :, 3] >= 128
        if al.sum(): med[p['id']] = np.median(C[:, :, :3][al], 0)
    for sid in a.slots.split(','):
        p = P[sid]; C, _, hid, V, cnt = wf.slot_data(A_, p, None, tempfile.mkdtemp()); ex = cnt > 0
        U = np.zeros(V.shape, bool)
        for ys, xs in small_tiles(ex, 16, 60).values(): U[ys, xs] = True
        n, lab, st, _ = cv2.connectedComponentsWithStats(U.astype(np.uint8), connectivity=8)
        order = [i for i in np.argsort(-st[1:, 4]) + 1 if st[i, 4] >= a.minblob][:a.blobs]
        res['base'][sid] = gates(a.layers, a.work, ec, sid)
        own = med[sid]; foreign = max((k for k in med if k != sid), key=lambda k: np.linalg.norm(med[k] - own))
        im0 = cv2.imread(os.path.join(a.layers, p['file']), -1); x0, y0 = p['offset']; h, w = im0.shape[:2]
        for bi in order:
            B = (lab == bi)[y0:y0 + h, x0:x0 + w]
            for d in a.defects.split(','):
                im = im0.copy(); bgr = im[:, :, :3]
                if d.startswith('rim'):
                    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); L[..., 0][B] = np.clip(L[..., 0][B] + float(d[3:]) * 2.55, 0, 255)
                    bgr[B] = cv2.cvtColor(L.astype(np.uint8), cv2.COLOR_LAB2BGR)[B]
                elif d == 'flat': bgr[B] = bgr[B].mean(0)
                elif d == 'blur': bgr[B] = cv2.GaussianBlur(bgr, (0, 0), 3)[B]
                elif d == 'foreign': bgr[B] = med[foreign]
                im[:, :, :3] = bgr
                ly = tempfile.mkdtemp(prefix='uinj_')
                for f in os.listdir(a.layers):
                    src = os.path.abspath(os.path.join(a.layers, f))
                    if f != p['file']: os.symlink(src, os.path.join(ly, f))
                cv2.imwrite(os.path.join(ly, p['file']), im)
                g = gates(ly, a.work, ec, sid); shutil.rmtree(ly)
                caught = [k for k, v in g.items() if v['ok'] is False and res['base'][sid][k]['ok'] is not False]
                res['cases'].append({'slot': sid, 'blob': int(st[bi, 4]), 'bbox': [int(v) for v in st[bi, :4]], 'defect': d, 'foreign': foreign if d == 'foreign' else None, 'caught': caught, 'gates': g})
                print(f"{sid:12s} blob {st[bi,4]:4d} {d:8s} caught {caught}", flush=True)
    tab = {}
    for c in res['cases']: tab.setdefault(c['defect'], []).append(bool(c['caught']))
    res['recall_any'] = {k: round(float(np.mean(v)), 3) for k, v in tab.items()}
    res['n'] = len(res['cases'])
    print(json.dumps(res['recall_any']))
    if a.json: json.dump(res, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
