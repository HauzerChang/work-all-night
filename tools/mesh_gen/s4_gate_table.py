#!/usr/bin/env python3
"""chunk379:布林閘全表比對(chunk377 教訓:只看挑選指標會漏回歸)。

用法: python tools/mesh_gen/s4_gate_table.py <eval_dir_A> <eval_dir_B> [--json out.json]
  eval_dir = rig_vNN/eval/<tag>(底下 <anim>/*.json)。
遞迴收集每個 json 中所有 key 以 "AC" 開頭且值為 bool 的欄位(含巢狀 dict 的 AC 子表),
輸出 A vs B 逐項差異;exit code 1 = B 有任一 A✅→B❌ 回歸。
"""
import json, os, sys, glob


def collect(obj, prefix, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f'{prefix}.{k}' if prefix else k
            if isinstance(v, bool) and str(k).upper().startswith('AC'):
                out[p] = v
            elif isinstance(v, dict):
                collect(v, p, out)


def gates(d):
    out = {}
    for f in sorted(glob.glob(os.path.join(d, '*', '*.json'))):
        anim = os.path.basename(os.path.dirname(f))
        name = os.path.splitext(os.path.basename(f))[0]
        try:
            collect(json.load(open(f)), f'{anim}/{name}', out)
        except Exception:
            pass
    return out


def main():
    a, b = sys.argv[1], sys.argv[2]
    ga, gb = gates(a), gates(b)
    keys = sorted(set(ga) | set(gb))
    reg, imp, new, gone = [], [], [], []
    for k in keys:
        va, vb = ga.get(k), gb.get(k)
        if va is None:
            new.append((k, vb))
        elif vb is None:
            gone.append((k, va))
        elif va and not vb:
            reg.append(k)
        elif vb and not va:
            imp.append(k)
    anims = sorted({k.split('/')[0] for k in keys})
    per = {an: sum(1 for k in gb if k.startswith(an + '/')) for an in anims}
    r = {'n_A': len(ga), 'n_B': len(gb), 'per_anim_B': per, 'regress': reg, 'improve': imp,
         'new_in_B': new, 'missing_in_B': gone,
         'fail_B': sorted(k for k, v in gb.items() if not v)}
    if '--json' in sys.argv:
        json.dump(r, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: r[k] for k in ('n_A', 'n_B', 'per_anim_B', 'regress', 'improve', 'new_in_B', 'missing_in_B')},
                     ensure_ascii=False))
    sys.exit(1 if reg else 0)


if __name__ == '__main__':
    main()
