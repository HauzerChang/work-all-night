"""chunk439 (i2i):AC5g self-ref 的「相對 REF」delta 檢查。

self-ref(s4_orient_ghost --self-ref 18)在 v85 子閘 0 餘裕,絕對 pass 不能當閘(chunk438)。
這裡改比 REF 版:新版 self 旗標中,離 REF 任何 self 旗標 > tol(Chebyshev px)的才算「新旗標」。

  python tools/mesh_gen/s4_self_delta.py <ref_og.json> <new_og.json> [--tol 12] [--k 1] [--dmargin 0] [--oh REF_OH NEW_OH] [--json out]

--oh:另比 s4_orient_hist(方向直方圖距離)的新旗標(同 tol;tails_mass 單件)→ `oh_new`;`AC5g_sd` = self 與 oh 皆 < k。
chunk439 校準(v85,n=1–3 塊注入 × 5 seeds):k=1 負對照(雜訊 σ3/σ6、原樣)45/45 綠;tier-1 綠的正對照救回 2/17。
chunk440:`--oh-dd 0.08`(tile 級 delta,REF/NEW oh 都要 --all-tiles)→ 負 0/45、救回 5/17、全件無害擾動(雜訊 σ1–3/blur/jpeg/亮度/飽和)oh 誤紅 1/16(439 tol12 為 6/16)。
→ 只報告(不進 all4);紅 = 去目視,不是擋版。

兩份 json 都要用同一組 --self-ref 參數、同一組 bc 遮罩產生(遮罩不同 → tile 集合不同,delta 無意義)。
判定:每件 新旗標數(dθ ≥ thr + dmargin 的)< k → pass。top-level 鍵 `AC5g_sd`。
"""
import argparse, json, sys


def tiles(r, part):
    p = r['parts'].get(part) or {}
    s = p.get('self')
    if s is None:
        return None
    return [tuple(q[:4]) for q in s.get('flag_tiles', [])]


def groups(ts, T=12):
    ts = list(ts); seen = set(); best = 0
    for i in range(len(ts)):
        if i in seen: continue
        st = [i]; seen.add(i); n = 0
        while st:
            j = st.pop(); n += 1
            for k in range(len(ts)):
                if k not in seen and abs(ts[k][0] - ts[j][0]) <= T and abs(ts[k][1] - ts[j][1]) <= T:
                    seen.add(k); st.append(k)
        best = max(best, n)
    return best


def oh_new(ref, new, tol=12, dd=None):
    """dd=None:439 規則(離 REF 任何旗標 > tol px)。dd=D(chunk440):tile 級 —— 新旗標且同 tile d_new − d_REF ≥ D
    (REF 無此 tile 也算);兩份 json 都要 s4_orient_hist --all-tiles。"""
    if dd is not None:
        if 'tiles' not in ref: sys.exit('--oh-dd 需要 REF oh json 用 s4_orient_hist --all-tiles 產生')
        BD = {(q[0], q[1]): q[2] for q in ref['tiles']}
        return [[q[0], q[1]] for q in new['flag_tiles'] if q[2] - BD.get((q[0], q[1]), -1) >= dd]
    B = [(q[0], q[1]) for q in ref['flag_tiles']]; N = [(q[0], q[1]) for q in new['flag_tiles']]
    return [list(n) for n in N if not any(max(abs(n[0] - b[0]), abs(n[1] - b[1])) <= tol for b in B)]


def delta(ref, new, tol=12, k=1, dmargin=0.0):
    out = {'tol': tol, 'k': k, 'dmargin': dmargin, 'parts': {}}
    for part in new['parts']:
        N = tiles(new, part); R = tiles(ref, part)
        if N is None:
            continue
        if R is None:
            sys.exit(f'REF json 沒有 parts.{part}.self —— 兩份都要用 --self-ref 產生')
        nw = [n for n in N if not any(max(abs(n[0] - r[0]), abs(n[1] - r[1])) <= tol for r in R)]
        gone = [r for r in R if not any(max(abs(n[0] - r[0]), abs(n[1] - r[1])) <= tol for n in N)]
        strong = [n for n in nw if n[2] >= n[3] + dmargin]
        out['parts'][part] = {'ref': len(R), 'new': len(N), 'new_only': len(nw), 'strong': len(strong),
                              'gone': len(gone), 'group': groups(strong), 'pass_': len(strong) < k,
                              'tiles': [list(t) for t in strong]}
    P = out['parts']
    out['AC5g_sd'] = all(v['pass_'] for v in P.values())
    out['sum_new'] = sum(v['strong'] for v in P.values())
    out['worst'] = max(P, key=lambda q: P[q]['strong']) if out['sum_new'] else None
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new')
    ap.add_argument('--tol', type=float, default=12); ap.add_argument('--k', type=int, default=1)
    ap.add_argument('--dmargin', type=float, default=0); ap.add_argument('--json'); ap.add_argument('--oh', nargs=2)
    ap.add_argument('--oh-dd', type=float, default=None, help='chunk440 建議 0.08:oh 改 tile 級 delta(見 oh_new)')
    a = ap.parse_args()
    o = delta(json.load(open(a.ref)), json.load(open(a.new)), a.tol, a.k, a.dmargin)
    if a.oh:
        t = oh_new(json.load(open(a.oh[0])), json.load(open(a.oh[1])), a.tol, a.oh_dd)
        o['oh_dd'] = a.oh_dd; o['oh_new'] = len(t); o['oh_tiles'] = t; o['AC5g_sd'] = bool(o['AC5g_sd'] and len(t) < a.k)
    s = json.dumps(o, indent=1, ensure_ascii=False)
    if a.json:
        open(a.json, 'w').write(s)
    print(json.dumps({k: o.get(k) for k in ('AC5g_sd', 'sum_new', 'oh_new', 'worst')}))


if __name__ == '__main__':
    main()
