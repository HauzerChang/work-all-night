"""S4 chunk347:強制去重(force dedup)—— rest 底墊裡「獨立會動的小前件」(吊牌、右手)整塊原圖複本換掉。
python tools/mesh_gen/s4_force_dedup.py --layers L --rest R --front tag_pendant,hand_right --out-rest OUT [--band 2] [--mode patch|telea]
       [--marker-out M] [--report J] [--patch 9] [--win 50] [--em 0]
背景:chunk346 的 AC10 去重用「與 rest 自身可見色異質(ΔE>foreign)」判幽靈 → 吊牌/右手只換掉一半(1191/2023、952/2281),
      剩下的仍是可辨識的吊牌/手指輪廓 → Arm_Sway 中吊牌右緣出現第二份(rest_sleeve_r 綁 arm_r 跟著位移)。
      這類前件「自己有骨、會相對底墊動」,其下方 rest 內容在任何動畫都可能露出 → 一律視為幽靈(結構判定,不看色差)。
目標 = rest α≥128 ∧ 指定前件 α≥128 ∧ 在前件內深 > band(band 內保留作接縫底墊,chunk345)。
來源 = rest 自身可見像素(未被任何前件 α≥128 蓋住)。mode patch:包成單件 layers 呼叫 s4_patch_fill.py(exemplar);telea:cv2.inpaint。
報告:target px、去重前/後「仍為前件複本」比例(box5 |rest−front|<10)。--marker-out:target 塗洋紅的 rest(配 s4_ghost_count 量曝光)。"""
import json, os, argparse, subprocess, sys, tempfile, cv2, numpy as np
ap = argparse.ArgumentParser()
ap.add_argument('--layers', required=True); ap.add_argument('--rest', required=True); ap.add_argument('--front', required=True)
ap.add_argument('--out-rest'); ap.add_argument('--band', type=int, default=2); ap.add_argument('--mode', default='patch', choices=['patch', 'telea'])
ap.add_argument('--marker-out'); ap.add_argument('--report'); ap.add_argument('--patch', type=int, default=9); ap.add_argument('--win', type=int, default=50)
ap.add_argument('--em', type=int, default=0); ap.add_argument('--thr', type=float, default=20.0, help='複本判定 box5 |rest−front| 均差門檻(chunk347 校準:吊牌 v8 0.70/v9 0.42/去重後 0.00;右手平移負對照 0.02)')
a = ap.parse_args(); W0, H0 = 460, 898
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); parts = {p['id']: p for p in m['parts']}
def full(pid):
    p = parts[pid]; im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0, 4), np.uint8); c[y:y + h, x:x + w] = im; return c
rest = cv2.imread(a.rest, -1); ra = rest[:, :, 3] >= 128
cover = np.zeros((H0, W0), bool); fr = np.zeros((H0, W0, 3), np.float32); fa = np.zeros((H0, W0), bool)
for pid in parts: cover |= full(pid)[:, :, 3] >= 128
FR, BD = [], {}   # 'tag_pendant:0' = 該件 band 覆寫(自由懸掛件無接縫 → 0;band 環本身就是吊牌色輪廓幽靈)
for x in [x for x in a.front.split(',') if x]:
    pid, _, b = x.partition(':'); FR.append(pid); BD[pid] = int(b) if b else a.band
tgt = np.zeros((H0, W0), bool)
for pid in FR:
    c = full(pid); o = c[:, :, 3] >= 128; fr[o] = c[o, :3]; fa |= o
    tgt |= ra & o & (cv2.distanceTransform(o.astype(np.uint8), cv2.DIST_L2, 5) > BD[pid])
def copy_map(img):
    d = np.abs(img[:, :, :3].astype(np.float32) - fr).mean(2); d[~(fa & ra)] = 255
    return (cv2.blur(d, (5, 5)) < a.thr) & tgt
def copy_frac(img): return round(float(copy_map(img)[tgt].mean()), 3)
R = {'front': FR, 'band': BD, 'target_px': int(tgt.sum()), 'copy_frac_before': copy_frac(rest), 'per_front': {}}
for pid in FR: R['per_front'][pid] = int((tgt & (full(pid)[:, :, 3] >= 128)).sum())
if a.marker_out:   # AC10t:只塗「仍是前件複本」的 target 像素 → 同 cfg 渲染 + s4_ghost_count = 每幀可見複本 px
    mk = rest.copy(); cm = copy_map(rest); mk[cm] = (255, 0, 255, 255); cv2.imwrite(a.marker_out, mk); R['marker_px'] = int(cm.sum())
if a.out_rest:
    if a.mode == 'telea':
        out = cv2.inpaint(np.ascontiguousarray(rest[:, :, :3]), (cover & ra).astype(np.uint8) * 255, 6, cv2.INPAINT_TELEA)
        res = rest.copy(); res[tgt, :3] = out[tgt]
    else:
        td = tempfile.mkdtemp(prefix='s4fd_')
        cv2.imwrite(os.path.join(td, 'rest.png'), rest)
        json.dump({'size': [W0, H0], 'parts': [{'id': 'rest', 'z': 0, 'offset': [0, 0], 'size': [W0, H0], 'file': 'rest.png'}]}, open(os.path.join(td, 'manifest.json'), 'w'))
        np.savez_compressed(os.path.join(td, 'exp.npz'), hidden=cover & ra, exposed=np.zeros((H0, W0), bool))
        ys, xs = np.nonzero(tgt); json.dump({'flag_tiles': [[int(y), int(x)] for y, x in zip(ys, xs)]}, open(os.path.join(td, 'gate.json'), 'w'))
        cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's4_patch_fill.py'), td, td + '/exp.npz', td + '/gate.json', td + '/out.png',
               '--slot', 'rest', '--tile', '1', '--grow', '0', '--patch', str(a.patch), '--win', str(a.win)] + (['--em', str(a.em)] if a.em else [])
        pf = subprocess.run(cmd, capture_output=True, text=True); R['patch_fill'] = json.loads(pf.stdout.strip().split('\n')[-1]) if pf.returncode == 0 else pf.stderr[-500:]
        res = rest.copy(); o = cv2.imread(td + '/out.png', -1); res[tgt, :3] = o[tgt, :3]
    assert (res[~tgt] == rest[~tgt]).all() and (res[:, :, 3] == rest[:, :, 3]).all()   # 只動 target RGB,α 與可見像素位元相同
    R['copy_frac_after'] = copy_frac(res); cv2.imwrite(a.out_rest, res)
print(json.dumps(R, ensure_ascii=False))
if a.report: json.dump(R, open(a.report, 'w'), ensure_ascii=False, indent=1)
