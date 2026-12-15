#!/usr/bin/env python3
"""chunk414 AC-fp:「改歸屬/移除碎屑」類修補的足跡歸因閘 —— 證明候選相對 REF 的合成 α 變化 *全部* 落在 src 件被移除像素的渲染足跡(+1px)內。
用途:AC3p/AC3d/AC14u 這類 α 幾何閘對「懸浮碎屑被移除」會報回歸(碎屑本身在塞口袋);若 AC-fp 通過,這些回歸 = 碎屑足跡本身,可依 log 裁決。
每幀:fp = dilate(REF src slot α − 候選 src slot α > 0, 3×3);報 α 變化(|Δα|≥--th)在 fp 內/外像素數;
AC14u 輔助:底墊 --under 在候選新可見(REF 不可見)的像素是否全在 fp 內(--order 給 slot 次序)。
python tools/mesh_gen/s4_footprint_delta.py <ref_fr> <cand_fr> --src hair_main [--under hair_under --order a,b,..] [--th 64] [--json out]
AC-fp = 足跡外 α 變化 0 且(有 --under 時)足跡外新可見底墊 0。正對照(chunk414):候選再把 tails_mass α 邊緣侵蝕 1px → 足跡外 >0 旗標。"""
import argparse, glob, json, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('cand'); ap.add_argument('--src', default='hair_main')
ap.add_argument('--under'); ap.add_argument('--order'); ap.add_argument('--th', type=int, default=64); ap.add_argument('--json'); a = ap.parse_args()
rd = lambda p: cv2.imread(p, -1)
n = len(glob.glob(f'{a.ref}/f[0-9][0-9].png') + glob.glob(f'{a.ref}/f[0-9][0-9][0-9].png')); fmt = '03d' if n > 100 else '02d'
above = None
if a.under: o = a.order.split(','); above = o[o.index(a.under) + 1:]
def vis(d, f):
    u = rd(f'{d}/slots/f{f}_{a.under}.png')
    if u is None: return None
    U = u[..., 3] >= 128; A = np.zeros_like(U)
    for s in above:
        x = rd(f'{d}/slots/f{f}_{s}.png')
        if x is not None: A |= x[..., 3] >= 128
    return U & ~A
rep = {'frames': []}
for i in range(n):
    f = format(i, fmt); ar = rd(f'{a.ref}/f{f}.png')[..., 3].astype(int); ac = rd(f'{a.cand}/f{f}.png')[..., 3].astype(int)
    fp = np.zeros(ar.shape, bool)
    for src in a.src.split(','):  # chunk416:--src 可逗號多件(足跡取聯集)
        sr, sc = rd(f'{a.ref}/slots/f{f}_{src}.png'), rd(f'{a.cand}/slots/f{f}_{src}.png')
        if sr is not None: fp |= (sr[..., 3].astype(int) - (0 if sc is None else sc[..., 3].astype(int))) > 0
    fp = cv2.dilate(fp.astype(np.uint8), np.ones((3, 3))) > 0; d = np.abs(ar - ac) >= a.th
    r = {'f': i, 'fp': int(fp.sum()), 'a_in': int((d & fp).sum()), 'a_out': int((d & ~fp).sum())}
    if a.under:
        vr, vc = vis(a.ref, f), vis(a.cand, f)
        if vc is not None:
            nv = vc & ~(vr if vr is not None else np.zeros_like(vc)); r['u_new_in'] = int((nv & fp).sum()); r['u_new_out'] = int((nv & ~fp).sum())
    rep['frames'].append(r)
S = lambda k: sum(r.get(k, 0) for r in rep['frames'])
rep.update({k: S(k) for k in ['fp', 'a_in', 'a_out', 'u_new_in', 'u_new_out']})
rep['ACfp'] = rep['a_out'] == 0 and rep['u_new_out'] == 0
if a.json: json.dump(rep, open(a.json, 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ['ACfp', 'fp', 'a_in', 'a_out', 'u_new_in', 'u_new_out']}))
