"""S4 chunk368:AC11r —— AC11c 的「Σslip 回歸」報告(防 --minlen 計數掩蓋)。
python tools/mesh_gen/s4_slip_regress.py <cand census.json> <ref census.json> [--abs 0.15] [--rel 0.25] [--floor 0.3] [--json J]
每層對 k(U|L)比 cont_slip_max:cand > ref + max(--abs, --rel×ref) 且 cand ≥ --floor → regress。
AC11r = 無 regress。另報 Σcont_slip_max(cand/ref)與 Σ(cont_slip_max×cont_px)(長度加權)。
動機:AC11c 只數「超門檻連續 px ≥ minlen」的對,8px 耳飾條等短邊 slip 0.2→1.08 也照樣 pass(chunk365 實例)。
校準(chunk368):正對照 v28 vs v27 —— head|earrings HT 0.209→1.075、Idle 0.131→0.641 必 regress;
負對照 v30 vs v29(綁定相同)與 v29 vs v28(只降)必 0。"""
import json, argparse
ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('ref')
ap.add_argument('--abs', type=float, default=0.15); ap.add_argument('--rel', type=float, default=0.25)
ap.add_argument('--floor', type=float, default=0.3); ap.add_argument('--json')
a = ap.parse_args()
def load(p): return {q['upper'] + '|' + q['lower']: q for q in json.load(open(p))['pairs']}
C, R = load(a.cand), load(a.ref)
reg, imp = [], []
for k in sorted(set(C) | set(R)):
    c = C.get(k, {}).get('cont_slip_max', 0.0); r = R.get(k, {}).get('cont_slip_max', 0.0)
    if c >= a.floor and c > r + max(a.abs, a.rel * r): reg.append([k, r, c, C[k].get('cont_px', 0), C[k].get('worst')])
    elif r >= a.floor and r > c + max(a.abs, a.rel * c): imp.append([k, r, c])
S = lambda D, w: round(sum(q['cont_slip_max'] * (q['cont_px'] if w else 1) for q in D.values()), 3)
out = {'AC11r': not reg, 'n_regress': len(reg), 'regress': reg, 'improve': imp,
       'sum_slip': [S(R, 0), S(C, 0)], 'sum_slip_len': [S(R, 1), S(C, 1)]}
if a.json: json.dump(out, open(a.json, 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
