#!/usr/bin/env python3
"""chunk364:anchor2 錨鄰居稽核(stale anchor 偵測)。
chunk363 教訓:改歸/改切邊後,舊 anchor2(line/pts)所在邊的「實際鄰居件」可能已換掉 → 錨綁到不再相鄰的骨,
造成新的滑移。本工具在 setup 最上層圖上,沿每條 anchor2 幾何取樣,找出 chain 件邊上 r px 內的「其他件」,
看它們的骨(slot 骨 + 其自身 anchor2 骨)是否含錨骨。

用法:python s4_anchor_audit.py <cfg.json> <spine_dir> <fr_dir> [--r 3] [--a 128] [--min-frac 0.2] [--json out]
  fr_dir 需有 slots/setup_<slot>.png(run.sh PER_SLOT=1 產出)。
SELF:錨骨 = 件自身骨(內部釘選)不稽核。鄰居預設含被蓋住的下層件(--top-only 只看最上層)。
判定:match_frac = 錨取樣點中「r px 內有鄰居件且該件骨集合含錨骨」的比例(分母 = 有任何鄰居的點)。
  < --min-frac → STALE;沒有任何鄰居 → ORPHAN(錨不在任何件交界上)。
"""
import json, argparse, os, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('cfg'); ap.add_argument('spine'); ap.add_argument('fr')
ap.add_argument('--r', type=int, default=3); ap.add_argument('--a', type=int, default=128)
ap.add_argument('--min-frac', type=float, default=0.2); ap.add_argument('--json')
ap.add_argument('--top-only', action='store_true')
A = ap.parse_args()
cfg = json.load(open(A.cfg)); sk = json.load(open(os.path.join(A.spine, 'jiuwei.json')))
slots = [s['name'] for s in sk['slots']]; sbone = {s['name']: s['bone'] for s in sk['slots']}
parent = {b['name']: b.get('parent') for b in sk['bones']}
masks = {}
for i, s in enumerate(slots):
    p = os.path.join(A.fr, 'slots', f'setup_{s}.png')
    if os.path.exists(p): masks[i] = np.asarray(Image.open(p).convert('RGBA'))[..., 3] >= A.a
H, W = next(iter(masks.values())).shape
top = np.full((H, W), -1, int)
for i in sorted(masks): top[masks[i]] = i            # 繪製順序:後畫在上
def near_ids(ys, xs):
    # 預設看所有層(被上層蓋住的下層件也算鄰居,例:袖口下的手);--top-only 只看最上層
    if A.top_only: return set(np.unique(top[ys, xs]).tolist())
    return {i for i, m in masks.items() if m[ys, xs].any()}
# 每件的「骨集合」= slot 骨 + chain anchor_bone/bones + anchor2 骨
bones_of = {s: {sbone[s]} for s in slots}
for ch in cfg.get('chains', []):
    bs = bones_of.setdefault(ch['slot'], set()); bs.add(ch['anchor_bone']); bs |= {b[0] for b in ch.get('bones', [])}
    bs |= {a['bone'] for a in ch.get('anchor2', []) if 'bone' in a}
    for a in ch.get('anchor2', []):   # chunk365 copy_from 錨:本件吃到來源件的骨
        if a.get('copy_from'): bs |= bones_of.get(a['copy_from'], set())
def samples(an):
    if an.get('pts') is not None: return np.asarray(an['pts'], float)
    (x0, y0), (x1, y1) = an['line']; n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    t = np.linspace(0, 1, n); return np.stack([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t], 1)
out = []
for ch in cfg.get('chains', []):
    me = slots.index(ch['slot']) if ch['slot'] in slots else None
    for k, an in enumerate(ch.get('anchor2', [])):
        if an.get('copy_from'):
            # chunk365:權重場複製錨 —— 稽核「來源件仍是切邊鄰居」(改歸/重切後來源不再相鄰 = stale)
            an = dict(an, bone='@' + an['copy_from'])
        if an['bone'] == sbone.get(ch['slot']):
            # 錨骨 = 件自身 slot 骨:內部釘選(例:sleeve_left 搬入像素 arm_l 點集),非接縫錨 → 不稽核
            out.append({'slot': ch['slot'], 'k': k, 'bone': an['bone'], 'kind': 'pts' if an.get('pts') is not None else 'line',
                        'n': len(samples(an)), 'n_adj': 0, 'match_frac': None, 'status': 'SELF', 'neighbors': {}}); continue
        P = samples(an); nb_cnt = {}; n_any = n_match = 0
        for x, y in P:
            xi, yi = int(round(x)), int(round(y))
            ys, xs = slice(max(0, yi - A.r), min(H, yi + A.r + 1)), slice(max(0, xi - A.r), min(W, xi + A.r + 1))
            ids = near_ids(ys, xs) - {-1, me}
            if not ids: continue
            n_any += 1; ok = False
            for j in ids:
                nb_cnt[slots[j]] = nb_cnt.get(slots[j], 0) + 1
                if an['bone'] in bones_of.get(slots[j], set()) or an['bone'] == '@' + slots[j]: ok = True
            n_match += ok
        frac = n_match / n_any if n_any else 0.0
        st = 'ORPHAN' if n_any == 0 else ('STALE' if frac < A.min_frac else 'OK')
        out.append({'slot': ch['slot'], 'k': k, 'bone': an['bone'], 'kind': 'pts' if an.get('pts') is not None else 'line',
                    'n': len(P), 'n_adj': n_any, 'match_frac': round(frac, 3), 'status': st,
                    'neighbors': dict(sorted(nb_cnt.items(), key=lambda kv: -kv[1])[:5])})
bad = [o for o in out if o['status'] in ('STALE', 'ORPHAN')]
res = {'n_anchor': len(out), 'n_bad': len(bad), 'bad': bad, 'all': out}
for o in out: print(f"{o['status']:6} {o['slot']}[{o['k']}] {o['kind']}→{o['bone']} n={o['n']} adj={o['n_adj']} match={o['match_frac']} nb={o['neighbors']}")
print(json.dumps({'n_anchor': len(out), 'n_bad': len(bad)}))
if A.json: json.dump(res, open(A.json, 'w'), ensure_ascii=False, indent=1)
