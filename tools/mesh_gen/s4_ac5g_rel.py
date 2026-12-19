"""chunk441 (i2k):tier-1 AC5g「相對 REF」裁定 —— 對全件無害重匯出(雜訊/blur/jpeg/resize/調色)不假紅。
REF/NEW 皆為 s4_orient_ghost.py --dump 的 JSON(同一 bc 遮罩格網;T=12)。
每件:excess = NEW 旗標 tile 中(REF 同 tile 非可判 'ok')或 Δθ_NEW − Δθ_REF ≥ --dd;rel 紅 = |excess| ≥ --k。
REF 沒有該件(或該件 REF 無 all_tiles)→ 退回 abs(tier-1 原判)。
校準(audit_441,v85 REF,tails_mass):全件無害擾動 35 例 abs 21/35 假紅 → rel 0/35;rig 級雜訊/原樣 95 例 abs 2 → rel 0;
v71/v73 ❌;塊注入 n8 26/30、n5 11/15(n1–3 小注入 abs 的「召回」與雜訊不可分)。
python tools/mesh_gen/s4_ac5g_rel.py REF.json NEW.json [--dd 12 --k 3] [--json out.json]"""
import argparse, json


def tiles(p):
    return {(q[0], q[1]): (q[5], q[6]) for q in p.get('all_tiles', []) if q[2] == 'ok'}


def rel(ref, new, dd=12.0, k=3):
    out = {}
    for pid, pn in new['parts'].items():
        ab = bool(pn['pass_'])
        pr = ref['parts'].get(pid)
        if pr is None or 'all_tiles' not in pr or 'all_tiles' not in pn:
            out[pid] = dict(mode='abs', abs_pass=ab, pass_=ab); continue
        R, N = tiles(pr), tiles(pn)
        ex = [[x, y, dn, None if (x, y) not in R else R[(x, y)][0]] for (x, y), (dn, th) in N.items()
              if dn > th and ((x, y) not in R or dn - R[(x, y)][0] >= dd)]
        out[pid] = dict(mode='rel', abs_pass=ab, pass_=len(ex) < k, n_excess=len(ex), excess=sorted(ex),
                        ref_flag=pr['flag'], new_flag=pn['flag'], judged=bool(pn.get('judged', pn['n_ok'] >= 5)))
    return {'AC5g_rel': all(v['pass_'] for v in out.values()), 'AC5g_abs': bool(new['AC5g']),
            'dd': dd, 'k': k, 'parts': out}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new')
    ap.add_argument('--dd', type=float, default=12); ap.add_argument('--k', type=int, default=3); ap.add_argument('--json')
    a = ap.parse_args()
    r = rel(json.load(open(a.ref)), json.load(open(a.new)), a.dd, a.k)
    if a.json: json.dump(r, open(a.json, 'w'), indent=1, ensure_ascii=False)
    bad = {p: (v['n_excess'], v['excess'][:6]) for p, v in r['parts'].items() if v['mode'] == 'rel' and v['n_excess']}
    print('AC5g_rel', r['AC5g_rel'], 'abs', r['AC5g_abs'], 'excess', bad,
          'abs_only', [p for p, v in r['parts'].items() if v['mode'] == 'abs'])


if __name__ == '__main__':
    main()
