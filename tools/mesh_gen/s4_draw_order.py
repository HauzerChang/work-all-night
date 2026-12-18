"""S4 畫序工具(chunk434 p3):以 Spine rig json 的 slot 順序作為真畫序。

背景:`s4_crack_reown_fix.order()` 依 manifest `-z` 排序,但 manifest 的 z=0 同時含最前的 `head`
與最後面的底墊件(hair_under*/hair_under2/pocket_under),且 manifest 不含 rig builder 產生的 `rest_*` 層。
chunk433 的 `seam_judge.py` 臨時修法「z=0 全放最後」又把 head 也放到最後(本模組修正)。

API
- spine_slots(spine_json)            → [(slot_name, setup_attachment_or_None), ...] 由後到前
- spine_order(man, spine_json)       → manifest parts 依真 slot 序(由後到前);不在 slots 的件附在最後並警告
- setup_visible_ids(spine_json)      → setup 有 attachment 的 slot 名集合(hair_under3a–n setup 為 null)
- legacy_order(man)                  → 舊 −z 排序(僅供對照)
- comp_stack(L, parts, upto=None, setup_dir=None, spine_json=None, rest=True)
    → 「畫到 upto 為止」合成(float 0–255 RGBA)。rest=True 且給 setup_dir 時,rest_* 等不在 manifest 的 slot
      從真渲染 setup_<slot>.png 取(1:1 圖層座標),依真序插入;setup 無 attachment 的件略過。
CLI:python s4_draw_order.py <layers> <spine.json> [--setup-dir <fr/slots>] [--setup-png <fr/setup.png>]
    印 legacy vs 真序差異,與(有 --setup-png 時)近似合成 vs 真渲染 setup 的不一致像素數。
"""
import os, sys, json, argparse, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4_ridge_ghost import canvas, W0, H0


def _load(sj):
    return json.load(open(sj)) if isinstance(sj, str) else sj


def spine_slots(spine_json):
    j = _load(spine_json); return [(s['name'], s.get('attachment')) for s in j['slots']]


def setup_visible_ids(spine_json):
    return {n for n, a in spine_slots(spine_json) if a}


def legacy_order(man):
    return sorted(man['parts'], key=lambda p: -p['z'])


def spine_order(man, spine_json):
    idx = {n: i for i, (n, _) in enumerate(spine_slots(spine_json))}
    miss = [p['id'] for p in man['parts'] if p['id'] not in idx]
    if miss: print('WARN s4_draw_order: manifest 件不在 slots:', miss, file=sys.stderr)
    return sorted(man['parts'], key=lambda p: idx.get(p['id'], 10 ** 6))


def _over(out, c):
    c = c.astype(np.float32) / 255; a = c[..., 3:]
    out[..., :3] = c[..., :3] * a + out[..., :3] * (1 - a); out[..., 3:] = a + out[..., 3:] * (1 - a)


def comp_stack(L, parts, upto=None, setup_dir=None, spine_json=None, rest=True, setup_only=True):
    out = np.zeros((H0, W0, 4), np.float32)
    if spine_json is None:
        seq = [('p', p) for p in parts]
    else:
        pid = {p['id']: p for p in parts}; seq = []
        for n, att in spine_slots(spine_json):
            if setup_only and not att: continue
            if n in pid: seq.append(('p', pid[n]))
            elif rest and setup_dir: seq.append(('s', n))
    for kind, x in seq:
        if kind == 'p': _over(out, canvas(L, x)); nm = x['id']
        else:
            im = cv2.imread(os.path.join(setup_dir, f'setup_{x}.png'), -1); nm = x
            if im is not None: _over(out, im)
        if nm == upto: break
    return out * 255


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('L'); ap.add_argument('spine'); ap.add_argument('--setup-dir'); ap.add_argument('--setup-png')
    ap.add_argument('--tol', type=float, default=12); ap.add_argument('--json'); a = ap.parse_args()
    man = json.load(open(os.path.join(a.L, 'manifest.json'))); sj = _load(a.spine)
    lo = [p['id'] for p in legacy_order(man)]; to = [p['id'] for p in spine_order(man, sj)]
    vis = setup_visible_ids(sj)
    # 逆序對:legacy 認為 A 在 B 前、真序相反
    inv = [(x, y) for i, x in enumerate(lo) for y in lo[i + 1:] if to.index(x) > to.index(y)]
    r = dict(n_parts=len(lo), legacy=lo, true=to, inversions=len(inv), inv_sample=inv[:12],
             not_setup_visible=[p for p in to if p not in vis])
    if a.setup_png:
        S = cv2.imread(a.setup_png, -1).astype(np.float32); m = S[..., 3] >= 250
        def bad(C):
            d = np.abs(C[..., :3] - S[..., :3]).max(-1); return int(((d > a.tol) & m).sum())
        r['mask_px'] = int(m.sum())
        r['bad_legacy'] = bad(comp_stack(a.L, legacy_order(man)))
        r['bad_true_parts'] = bad(comp_stack(a.L, spine_order(man, sj), spine_json=sj, rest=False))
        if a.setup_dir:
            r['bad_true_rest'] = bad(comp_stack(a.L, spine_order(man, sj), spine_json=sj, setup_dir=a.setup_dir))
    print(json.dumps({k: v for k, v in r.items() if k not in ('legacy', 'true')}, ensure_ascii=False))
    if a.json: json.dump(r, open(a.json, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
