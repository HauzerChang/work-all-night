"""產生 bridge(Codex/GPT 生圖)任務:每個任務 = 輸入圖 + 遮罩 + 原圖參照 + 任務單。
python scripts/bridge_prep.py <layers> <labels.png> <seeds.json> <src.png> <bridge_root> <record_dir> [task ...]
- 輸入圖:該零件(含目前 CPU 補墊)放在純洋紅 #FF00FF 底,裁切後等比放大到 GPT 出圖尺寸(1024² / 1536×1024 / 1024×1536)
- 遮罩:白 = 允許重畫(= 補墊區中動畫會露出的部分,外擴幾 px),黑 = 不可改
- 原圖參照:同一框的原圖(含其他零件),讓 GPT 知道周圍長什麼樣
- record_dir/<task>.json 記錄裁切框與縮放,bridge_apply.py 用來精準貼回
"""
import sys, os, json
import cv2, numpy as np

L, lab_p, seeds_p, src_p, B, REC = sys.argv[1:7]
only = set(sys.argv[7:])
os.makedirs(REC, exist_ok=True)
src = cv2.imread(src_p, -1); H, W = src.shape[:2]
lab = cv2.imread(lab_p, -1)
names = ['bg'] + [p['id'] for p in json.load(open(seeds_p, encoding='utf-8'))['parts']]
man = {p['id']: p for p in json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))['parts']}
MAG = np.array([255, 0, 255], np.float32)   # BGR 洋紅


def full(pid):
    p = man[pid]; im = cv2.imread(os.path.join(L, p['file']), -1)
    c = np.zeros((H, W, 4), np.uint8); x, y = p['offset']; h, w = im.shape[:2]; c[y:y + h, x:x + w] = im
    return c


def own(pid):
    return lab == names.index(pid) if pid in names else np.zeros((H, W), bool)


def ell(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def over(layers):
    o = np.zeros((H, W, 4), np.float32)
    for c in layers:   # 後→前
        c = c.astype(np.float32) / 255; a = c[:, :, 3:]
        o[:, :, :3] = c[:, :, :3] * a + o[:, :, :3] * (1 - a); o[:, :, 3:] = a + o[:, :, 3:] * (1 - a)
    return o


def on_mag(o):
    a = o[:, :, 3:]
    return (o[:, :, :3] * 255 * a + MAG * (1 - a)).astype(np.uint8)


TASKS = {}
fang = own('fang_L') | own('fang_R')
headc = full('head'); shellc = full('shell'); underc = full('under')
# 1. 嘴腔:頭層補墊中被鰲牙蓋住的部分(鰲牙張開會露出)
m1 = (headc[:, :, 3] > 0) & ~own('head') & (cv2.dilate(fang.astype(np.uint8), ell(4)) > 0)
TASKS['mouth'] = dict(part='head', layers=[headc], mask=m1, pad=70, title='嘴腔內側(鰲牙底下)')
# 2. 背甲被頭擋住的邊:背甲補墊中被頭蓋住的部分
m2 = (shellc[:, :, 3] > 0) & ~own('shell') & (cv2.dilate(own('head').astype(np.uint8), ell(4)) > 0)
TASKS['shell_rim'] = dict(part='shell', layers=[shellc], mask=m2, pad=50, title='背甲前緣(頭部底下)')
# 3. 腹部:拿掉六隻腳後,腹部陰影層露出的部分
m3 = (underc[:, :, 3] > 20) & ~(shellc[:, :, 3] > 128) & ~(headc[:, :, 3] > 128)
TASKS['belly'] = dict(part='under', layers=[underc, shellc, headc], mask=m3, pad=40, title='腹部底面(腳縫間露出)')

SIZES = [(1024, 1024), (1536, 1024), (1024, 1536)]
ctx_full = cv2.cvtColor(src, cv2.COLOR_BGRA2BGR)
ctx_full = (src[:, :, :3].astype(np.float32) * (src[:, :, 3:] / 255) + MAG * (1 - src[:, :, 3:] / 255)).astype(np.uint8)
for name, t in TASKS.items():
    if only and name not in only: continue
    m = t['mask']
    ys, xs = np.nonzero(m)
    x0, y0, x1, y1 = xs.min() - t['pad'], ys.min() - t['pad'], xs.max() + t['pad'], ys.max() + t['pad']
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    cw, ch = x1 - x0, y1 - y0
    tw, th = min(SIZES, key=lambda s: abs(np.log((s[0] / s[1]) / (cw / ch))))
    s = min(tw / cw, th / ch)
    ox, oy = (tw - cw * s) / 2, (th - ch * s) / 2
    M = np.array([[s, 0, ox - x0 * s], [0, s, oy - y0 * s]], np.float32)
    o = over(t['layers'])
    inp = cv2.warpAffine(on_mag(o), M, (tw, th), flags=cv2.INTER_CUBIC, borderValue=(255, 0, 255))
    mk = cv2.warpAffine((cv2.dilate(m.astype(np.uint8), ell(2)) * 255), M, (tw, th), flags=cv2.INTER_LINEAR)
    mk = np.where(mk > 127, 255, 0).astype(np.uint8)
    ctx = cv2.warpAffine(ctx_full, M, (tw, th), flags=cv2.INTER_CUBIC, borderValue=(255, 0, 255))
    prev = inp.copy(); prev[mk > 0] = (0.45 * prev[mk > 0] + 0.55 * np.array([255, 255, 0])).astype(np.uint8)
    tag = f'm4_{name}'
    for suffix, img in (('input', inp), ('mask', mk), ('context', ctx), ('preview', prev)):
        cv2.imwrite(os.path.join(B, 'ref', f'{tag}_{suffix}.png'), img)
        cv2.imwrite(os.path.join(REC, f'{tag}_{suffix}.png'), img)
    json.dump({'task': name, 'part': t['part'], 'crop': [int(x0), int(y0), int(x1), int(y1)], 'size': [tw, th], 'M': M.tolist(),
               'mask_px': int(m.sum())}, open(os.path.join(REC, f'{tag}.json'), 'w'), indent=1)
    np.save(os.path.join(REC, f'{tag}_mask_full.npy'), m)
    print(name, 'crop', (x0, y0, x1, y1), '->', (tw, th), 'scale %.2f' % s, 'mask px', int(m.sum()))
