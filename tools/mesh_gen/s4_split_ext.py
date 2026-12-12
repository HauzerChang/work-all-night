#!/usr/bin/env python
"""chunk400 (d2):把「延伸件比原件多出來的像素」拆成獨立底墊 part(幀相依顯示用)。
<base_layers> 的 <slot> 與 <ext_layers> 的同 slot(同畫布,s4_tail_extend.py 產)差集 → 新 part <new>(同 offset/size、同 bone 由 cfg underlay 指定)。
base 的 <slot> 不動;out = base 複本 + 新 part 圖檔 + manifest 新條目(插在 slot 之後)。
用法:python s4_split_ext.py <base_layers> <ext_layers> <out_layers> --slot hair_under --new hair_under3 [--keep-mask m.png]
"""
import argparse, json, os, shutil
import cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('base'); ap.add_argument('ext'); ap.add_argument('out')
ap.add_argument('--slot', default='hair_under'); ap.add_argument('--new', default='hair_under3')
ap.add_argument('--keep-mask', help='可選:新 part 圖層座標遮罩(白=保留),用來逐輪修剪')
a = ap.parse_args()
bm = json.load(open(os.path.join(a.base, 'manifest.json'))); bp = next(p for p in bm['parts'] if p['id'] == a.slot)
em = json.load(open(os.path.join(a.ext, 'manifest.json'))); ep = next(p for p in em['parts'] if p['id'] == a.slot)
assert bp['offset'] == ep['offset'] and bp['size'] == ep['size'], '畫布不同:ext 須以 base 為輸入、pad 0'
B = cv2.imread(os.path.join(a.base, bp['file']), -1); E = cv2.imread(os.path.join(a.ext, ep['file']), -1)
d = (E[..., 3] >= 128) & ~(B[..., 3] >= 128)
if a.keep_mask: d &= cv2.imread(a.keep_mask, 0) > 127
N = np.zeros_like(E); N[d] = E[d]
if os.path.exists(a.out): shutil.rmtree(a.out)
shutil.copytree(a.base, a.out)
fn = os.path.join(os.path.dirname(bp['file']), a.new + '.png') if os.path.dirname(bp['file']) else a.new + '.png'
cv2.imwrite(os.path.join(a.out, fn), N)
np_ = dict(bp); np_['id'] = a.new; np_['file'] = fn
for k in list(np_):
    if k not in ('id', 'file', 'offset', 'size') and not isinstance(np_[k], (int, float, str, list)): np_.pop(k)
om = json.load(open(os.path.join(a.out, 'manifest.json'))); om['parts'] = [p for p in om['parts'] if p['id'] != a.new]
om['parts'].insert(next(i for i, p in enumerate(om['parts']) if p['id'] == a.slot) + 1, np_)
json.dump(om, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({'new': a.new, 'px': int(d.sum()), 'file': fn}))
