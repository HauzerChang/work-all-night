"""曲線品質(S4 s4_rig_motion_metric 同口徑,改為一次性動畫):
stall_frac = 每條 bone timeline(>=3 key)在「首尾 key 之間」|速度| < 峰值 10% 的時間比例平均;純正弦 ≈ 0.064-0.067。
每個 key 都 ease 煞車(走走停停)會偏高。python scripts/motion_metric.py <skeleton.json> [anim]"""
import sys, json, os
try:
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass


def _curve_tools_dir():
    """curve_tools.py 在 spine-ai-editor skill 的 assets/；環境變數 SPINE_AI_EDITOR_ASSETS 優先，否則在 ~/.claude 底下找。"""
    env = os.environ.get('SPINE_AI_EDITOR_ASSETS')
    if env:
        if os.path.exists(os.path.join(env, 'curve_tools.py')):
            return env
        print(f'SPINE_AI_EDITOR_ASSETS={env} 底下沒有 curve_tools.py，改在 ~/.claude 底下找', file=sys.stderr)
    home = os.path.join(os.path.expanduser('~'), '.claude')
    for root in (os.path.join(home, 'skills'), os.path.join(home, 'plugins')):
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in ('node_modules', '.git', '__pycache__', '.venv')]
            if 'curve_tools.py' in fns and dp.replace('\\', '/').endswith('spine-ai-editor/assets'):
                return dp
    sys.exit('找不到 curve_tools.py：需要 spine-ai-editor skill，或設 SPINE_AI_EDITOR_ASSETS=<那個 skill 的 assets 資料夾>')


sys.path.insert(0, _curve_tools_dir())
import curve_tools as ct
sk = json.load(open(sys.argv[1])); A = sk['animations'][sys.argv[2] if len(sys.argv) > 2 else 'win']
dur = ct.anim_duration(A); fps = 240; res = {}
for bn, tls in A['bones'].items():
    for p, fr in tls.items():
        if p not in ct.PROP_FIELDS or len(fr) < 3: continue
        t0, t1 = fr[0].get('time', 0), fr[-1].get('time', 0)
        n = int((t1 - t0) * fps)
        if n < 4: continue
        fields = [f for f, _ in ct.PROP_FIELDS[p]]
        vals = [ct.eval_timeline(fr, p, t0 + i / fps, dur) for i in range(n + 1)]
        v = [max(abs(vals[i + 1][f] - vals[i][f]) for f in fields) * fps for i in range(n)]
        pk = max(v)
        if pk < 1e-6: continue
        res[f'{bn}.{p}'] = round(sum(1 for x in v if x < 0.1 * pk) / n, 3)
print(json.dumps({'stall_frac_mean': round(sum(res.values()) / len(res), 3), 'n_timelines': len(res), 'worst': sorted(res.items(), key=lambda kv: -kv[1])[:5]}, ensure_ascii=False))

# 一次性動畫版:「非極值煞車」= 值朝同方向持續通過的中間 key,速度掉到兩側段峰值 10% 以下的個數(應為 0)
bad, checked = [], 0
for bn, tls in A['bones'].items():
    for p, fr in tls.items():
        if p not in ct.PROP_FIELDS or len(fr) < 3: continue
        fields = [f for f, _ in ct.PROP_FIELDS[p]]
        for k in range(1, len(fr) - 1):
            ta, tb, tc = fr[k - 1].get('time', 0), fr[k].get('time', 0), fr[k + 1].get('time', 0)
            for f in fields:
                a, b, c = (ct.eval_timeline(fr, p, t, dur)[f] for t in (ta, tb, tc))
                if (b - a) * (c - b) <= 0 or abs(b - a) < 1e-3 or abs(c - b) < 1e-3: continue   # 極值或停住:允許速度 0
                checked += 1
                e = 1e-3
                vk = abs(ct.eval_timeline(fr, p, tb + e, dur)[f] - ct.eval_timeline(fr, p, tb - e, dur)[f]) / (2 * e)
                seg_pk = max(abs(c - b) / (tc - tb), abs(b - a) / (tb - ta))
                if vk < 0.1 * seg_pk: bad.append(f'{bn}.{p}.{f}@{tb}')
print(json.dumps({'non_extremum_keys_checked': checked, 'braking_keys': bad}, ensure_ascii=False))
