"""S4 rig 動畫曲線品質量測(補 validator_v1 stiffness 的盲點)。
python tools/mesh_gen/s4_rig_motion_metric.py jiuwei.json [--anim Idle] [--skip ears]
- stiffness_ex:validator_v1 同口徑,但排除刻意抽動骨(預設 ears),否則被單一 twitch 主導。
- stall_frac:擺盪型 timeline 中 |速度| < 峰值 10% 的時間比例平均。純正弦理論值 ≈ 0.064;
  4 鍵 ease-in-out(每鍵煞車)會偏高 —— 這就是「走走停停」,stiffness 量不到(兩側速度都 0 → 連續)。
校準:純 sine 取樣 → 0.064;v1 ease 4 鍵 → 見 log。
- stiffness_true(chunk374):鍵處速度跳變(eps→0)。catmull(v35)0.06–0.12;smooth="hermite" ≈0。
"""
import sys, json, glob, argparse, math
sys.path.insert(0, (glob.glob('/root/.claude/skills/synced/*/spine-ai-editor/assets') + glob.glob('/root/.claude/plugins/synced/*/*/skills/spine-ai-editor/assets'))[0])  # chunk415 路徑容錯
import curve_tools as ct
def metric(sk, anim='Idle', skip=('ears',), fps=120):
    A = sk['animations'][anim]; dur = ct.anim_duration(A)
    sub = {'bones': {b: t for b, t in A['bones'].items() if b not in skip}}
    st = []
    for bn, tls in sub['bones'].items():
        for p, fr in tls.items():
            if p not in ct.PROP_FIELDS or len(fr) < 3: continue
            k = ct.PROP_FIELDS[p][-1][0]
            n = int(dur * fps); vs = [ct.eval_timeline(fr, p, i / fps, dur)[k] for i in range(n + 1)]
            v = [abs(vs[i + 1] - vs[i]) * fps for i in range(n)]
            pk = max(v)
            if pk < 1e-6: continue
            st.append(sum(1 for x in v if x < 0.1 * pk) / n)
    # chunk374 stiffness_true:eps→0(fps 30000)只留鍵處真速度跳變;fps30 的 stiffness_ex 含曲率底(|v''|·eps,純 sine 也非 0)
    return {'stiffness_ex': round(ct.stiffness_metric(sub, dur), 3), 'stiffness_true': round(ct.stiffness_metric(sub, dur, fps=30000), 4), 'stall_frac': round(sum(st) / len(st), 3), 'n_tl': len(st)}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('j'); ap.add_argument('--anim', default='Idle'); ap.add_argument('--skip', default='ears')
    a = ap.parse_args(); print(json.dumps(metric(json.load(open(a.j)), a.anim, tuple(a.skip.split(',')))))
