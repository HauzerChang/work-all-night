#!/usr/bin/env python3
"""chunk415 (i8):改歸屬類修補的「孤島可見度」量測(報告用,非判閘)。
島足跡 = REF 與候選的 src slot α 差 ≥64(PER_SLOT 渲染)。每動畫每幀:
  floating = 足跡內 REF「src 以外全件」合成 α<0.5 的 px(島懸浮在背景上;>0 才算 413 型碎屑)
  holes    = 足跡內候選合成 α<128 的 px
  speck ΔE = 島像素 vs 7×7 外環中位數的 Lab ΔE(背景 = 深藍 [5,6,17]);--measure ref 用 REF 足跡,cand 用候選中島的新位置
           (候選合成與 REF 差 >24 且不在 REF 足跡;不足 2px 則用 REF 足跡中不變的像素)。
python tools/mesh_gen/s4_speck_contrast.py <ref_q> <cand_q> [--src hair_main] [--json out]
  ref_q / cand_q = quick_ac5t / pq.sh 的 $Q/<tag>(底下 <anim>/fr/fNN.png 與 slots/fNN_<slot>.png)。
校準(chunk415):v68 vs 島 #4→skirt:REF 10.5、候選 8.2;正對照(REF 足跡像素壓暗 60%)22.3 ✅;島 #2→choker 3.9/3.9(中性)。"""
import argparse, glob, json, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('rq'); ap.add_argument('cq'); ap.add_argument('--src', default='hair_main'); ap.add_argument('--json')
ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish'); a = ap.parse_args()
def alpha(p):
    x = cv2.imread(p, -1); return x[..., 3] if x.ndim == 3 else x
def lab(im):
    al = im[..., 3:] / 255.; rgb = (im[..., :3] * al + np.array([17, 6, 5]) * (1 - al)).astype(np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_BGR2Lab).astype(float) * [100 / 255, 1, 1] - [0, 128, 128]
def speck(im, fp):
    L = lab(im); k = fp.astype(np.uint8); ring = (cv2.dilate(k, np.ones((7, 7))) > 0) & ~(cv2.dilate(k, np.ones((3, 3))) > 0)
    return float(np.linalg.norm(L[fp] - np.median(L[ring], 0), axis=1).mean())
out = {}
for A in a.anims.split(','):
    r = dict(fp=0, floating=0, holes=0, speck_ref=[], speck_cand=[])
    for f in sorted(glob.glob(f'{a.rq}/{A}/fr/f[0-9][0-9].png')):
        n = os.path.basename(f)[:3]
        fp = (alpha(f'{a.rq}/{A}/fr/slots/{n}_{a.src}.png').astype(int) - alpha(f'{a.cq}/{A}/fr/slots/{n}_{a.src}.png').astype(int)) >= 64
        if not fp.any(): continue
        oth = np.zeros(fp.shape)
        for s in glob.glob(f'{a.rq}/{A}/fr/slots/{n}_*.png'):
            if not s.endswith(f'_{a.src}.png'): oth = 1 - (1 - oth) * (1 - alpha(s) / 255.)
        ri, ci = cv2.imread(f, -1), cv2.imread(f'{a.cq}/{A}/fr/{n}.png', -1)
        r['fp'] += int(fp.sum()); r['floating'] += int((fp & (oth < .5)).sum()); r['holes'] += int((fp & (ci[..., 3] < 128)).sum())
        r['speck_ref'].append(speck(ri, fp))
        d = np.abs(ci.astype(int) - ri.astype(int)).max(-1) > 24; fc = d & ~fp
        if fc.sum() < 2: fc = fp & ~d
        if fc.any(): r['speck_cand'].append(speck(ci, fc))
    r['speck_ref'] = round(float(np.mean(r['speck_ref'])), 2) if r['speck_ref'] else None
    r['speck_cand'] = round(float(np.mean(r['speck_cand'])), 2) if r['speck_cand'] else None
    out[A] = r; print(A, r)
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
