#!/usr/bin/env python3
"""chunk428 (i2d2):AC5h 旗標的「V/H 之間 α=0 細縫」修補 —— 線稿重歸屬(outline re-ownership)。

chunk427 發現 hair_front_l/r、skirt 的 AC5h 旗標邊不是剪影,而是後件 α 在前件輪廓外 1–3px 的一條 **α=0 細縫**(V 與 H 被切開);
setup 下細縫由更後面的件(tails_mass / hair_main…)透出 = 原圖前件的線稿色。動畫前件擺開 → 細縫跟著曝光、形狀平行 Γ(AC5h)。
膨脹(s4_shape_ghost_fix)只動 front,細縫在 front 外,所以修不到。

修法(setup 合成逐位元不變):
  G    = close(α, r) \\ α ∩ dilate(E∩par, near) ∩ setup 合成 α ≥ 250(只填內部細縫,不碰角色外輪廓)
  owner= G 內每像素最近的「繪製順序在本件之後」的件 q(α≥128 距離 ≤ --own-d)
  q    : α=255、RGB = 「畫到 q 為止」的合成色 → q 之後的件照常疊 → setup 不變;線稿跟著前件 q 走(美術上正確)
  本件 : α=255、RGB = TELEA 本件色(setup 被 q 全蓋)→ 動畫曝光時是本件連續色,不再有縫
python tools/mesh_gen/s4_crack_reown_fix.py <layers_in> <layers_out> --mask-dir <bc> --parts a,b [--r 2] [--near 6] [--own-d 3] [--no-owner]
  --seed-front:種子改 dilate(front, near)= 全件 V/H 細縫(chunk428 r3)。
  --clean-behind:更後件在 G 上的線稿色改 TELEA 自身色(chunk428 r5;否則 AC5w/AC5p 把它當曝光怪補料)。
  --no-owner:只填本件(線稿留給後件;setup 會變,僅供對照)。
"""
import argparse, json, os, shutil, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4_ridge_ghost import canvas, W0, H0
from s4_shape_ghost import measure


def order(man):
    # ⚠️ chunk434:此為舊 −z 序,**不是** Spine 真畫序 —— manifest z=0 同時含最前的 head 與最後面的底墊件
    #   (hair_under*/hair_under2/pocket_under),且不含 rest_*。實測 v81:此序近似合成 vs 真渲染 setup 100,875px 不符,
    #   真 slot 序 + rest_* = 0px。新工作改用 s4_draw_order.spine_order / comp_stack(本函式保留以重現歷史 build)。
    return sorted(man['parts'], key=lambda p: -p['z'])  # 同 s4_setup_composite_diff:先畫(後)→ 後畫(前)


def comp_upto(L, parts, upto):
    out = np.zeros((H0, W0, 4), np.float32)
    for p in parts:
        c = canvas(L, p).astype(np.float32) / 255; a = c[..., 3:]
        out[..., :3] = c[..., :3] * a + out[..., :3] * (1 - a); out[..., 3:] = a + out[..., 3:] * (1 - a)
        if p['id'] == upto: break
    return out * 255


def bounds(L, p):
    x, y = p['offset']; im = cv2.imread(os.path.join(L, p['file']), -1); h, w = im.shape[:2]
    b = np.zeros((H0, W0), bool); b[y:y + h, x:x + w] = True; return b, (x, y, w, h)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('lin'); ap.add_argument('lout'); ap.add_argument('--mask-dir', required=True)
    ap.add_argument('--parts', required=True); ap.add_argument('--r', type=int, default=2); ap.add_argument('--near', type=int, default=6)
    ap.add_argument('--own-d', type=float, default=3); ap.add_argument('--no-owner', action='store_true')
    ap.add_argument('--clean-behind', action='store_true', help='r5:畫在本件之前(更後)的件在 G 上 RGB 改 TELEA 自身色(線稿不留在後件;setup 被本件蓋 → 不變)')
    ap.add_argument('--seed-front', action='store_true', help='seed = dilate(front, near)(全件細縫,不限 AC5h 旗標邊;r3)')
    ap.add_argument('--dmax', type=float, default=6); ap.add_argument('--cos', type=float, default=0.95)
    ap.add_argument('--edil', type=int, default=1); ap.add_argument('--gi', type=int, default=2)
    a = ap.parse_args(); a.unweighted = False; a.interior = True
    if os.path.abspath(a.lin) != os.path.abspath(a.lout):
        shutil.rmtree(a.lout, ignore_errors=True); shutil.copytree(a.lin, a.lout)
    L = a.lout; man = json.load(open(os.path.join(L, 'manifest.json'))); ORD = order(man); P = {p['id']: p for p in man['parts']}
    pos = {p['id']: i for i, p in enumerate(ORD)}; log = {}
    for pid in a.parts.split(','):
        p = P[pid]; mk = dict(np.load(os.path.join(a.mask_dir, f'{pid}.npz'))); C = canvas(L, p); al = C[..., 3] >= 128
        r, E, par, *_ = measure(al, mk, a)
        seed = cv2.dilate(((mk['front'] if a.seed_front else (E & par))).astype(np.uint8), np.ones((2 * a.near + 1,) * 2, np.uint8)) > 0
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.r + 1,) * 2)
        full = comp_upto(L, ORD, None)
        G = (cv2.morphologyEx(al.astype(np.uint8), cv2.MORPH_CLOSE, k) > 0) & ~al & seed & (full[..., 3] >= 250)
        bp, (x, y, w, h) = bounds(L, p); G &= bp
        own = {}
        if not a.no_owner:
            best = np.full((H0, W0), 1e9, np.float32); lab = np.full((H0, W0), -1, np.int32); cands = [q for q in ORD if pos[q['id']] > pos[pid]]
            for i, q in enumerate(cands):
                qa = canvas(L, q)[..., 3] >= 128
                if not (qa & cv2.dilate(G.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).any(): continue
                d = cv2.distanceTransform((~qa).astype(np.uint8), cv2.DIST_L2, 5)
                m = d < best; best[m] = d[m]; lab[m] = i
            Gown = G & (best <= a.own_d); G = Gown
            for i in np.unique(lab[G]):
                q = cands[i]; Gq = G & (lab == i); bq, (qx, qy, qw, qh) = bounds(L, q); Gq &= bq
                cu = comp_upto(L, ORD, q['id']); Gq &= cu[..., 3] >= 250
                Cq = canvas(L, q); Cq[Gq, :3] = np.clip(np.round(cu[Gq, :3]), 0, 255).astype(np.uint8); Cq[Gq, 3] = 255
                cv2.imwrite(os.path.join(L, q['file']), Cq[qy:qy + qh, qx:qx + qw]); own[q['id']] = int(Gq.sum())
                G = G & ~(Gown & (lab == i) & ~Gq)  # 前件放不下的像素本件也不填
        rgb = np.ascontiguousarray(C[..., :3]); fill = cv2.inpaint(rgb, (~al).astype(np.uint8), 5, cv2.INPAINT_TELEA)
        C2 = C.copy(); C2[G, :3] = fill[G]; C2[G, 3] = 255
        cv2.imwrite(os.path.join(L, p['file']), C2[y:y + h, x:x + w])
        beh = {}
        if a.clean_behind and G.any():
            for q in ORD[:pos[pid]]:
                Cq = canvas(L, q); m = G & (Cq[..., 3] > 0)
                if not m.any(): continue
                bq, (qx, qy, qw, qh) = bounds(L, q)
                fq = cv2.inpaint(np.ascontiguousarray(Cq[..., :3]), (G | (Cq[..., 3] < 128)).astype(np.uint8), 5, cv2.INPAINT_TELEA)
                Cq[m, :3] = fq[m]; cv2.imwrite(os.path.join(L, q['file']), Cq[qy:qy + qh, qx:qx + qw]); beh[q['id']] = int(m.sum())
        r2 = measure(C2[..., 3] >= 128, mk, a)[0]
        log[pid] = dict(gap=int(G.sum()), owners=own, behind=beh, before=r, after=r2)
        print(pid, 'gap', int(G.sum()), 'owners', own, 'behind', beh, 'E', r['E'], '->', r2['E'], 'test', r['test'], '->', r2['test'])
    json.dump(log, open(os.path.join(L, 'crack_reown_fix.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
