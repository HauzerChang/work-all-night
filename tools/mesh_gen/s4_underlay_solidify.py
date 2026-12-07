"""S4 chunk371:底墊件 feather α 加實(AC3s 長期 ❌ 分解:cluster A = hair_under feather 區 α<128,尾巴擺走 → 半透底縫)。
s4_underlay.py --feather F 產生 α = 255·(1 − d/F)(d = 距 from 不透明區);本工具反推 d = F·(1 − α/255),
重算 α' = 255 (d ≤ solid) / 255·(1 − (d−solid)/feather_new)。只在 setup 被 cover 件們 α≥250 蓋住處加實(setup 合成不變);
--roi 限範圍。RGB 不動(已是 Telea 暗髮色)。
python tools/mesh_gen/s4_underlay_solidify.py --layers L --out L2 --part hair_under --cover tails_mass[,..] --feather-old 10 --solid 5 --feather 10 [--roi x0,y0,x1,y1]"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser()
for k in ['--layers', '--out', '--part', '--cover']: ap.add_argument(k, required=True)
ap.add_argument('--feather-old', type=float, default=10); ap.add_argument('--solid', type=float, default=5)
ap.add_argument('--feather', type=float, default=10); ap.add_argument('--roi', default=None)
ap.add_argument('--report', default=None); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.out, 'manifest.json'))); W, H = m['size']
def part(pid): return next(q for q in m['parts'] if q['id'] == pid)
def full_a(pid):
    p = part(pid); im = cv2.imread(os.path.join(a.out, p['file']), -1); c = np.zeros((H, W), np.uint8)
    ox, oy = p['offset']; h, w = im.shape[:2]; c[oy:oy + h, ox:ox + w] = im[:, :, 3]; return c
cov = np.zeros((H, W), bool)
for c in a.cover.split(','): cov |= full_a(c) >= 250
P = part(a.part); fp = os.path.join(a.out, P['file']); im = cv2.imread(fp, -1); ox, oy = P['offset']; h, w = im.shape[:2]
al = im[:, :, 3].astype(np.float32); cv_ = cov[oy:oy + h, ox:ox + w].copy()
if a.roi:
    x0, y0, x1, y1 = map(int, a.roi.split(',')); r = np.zeros_like(cv_); r[max(0, y0 - oy):max(0, y1 - oy), max(0, x0 - ox):max(0, x1 - ox)] = True; cv_ &= r
d = a.feather_old * (1 - al / 255.)
new = np.where(d <= a.solid, 255., 255. * (1 - (d - a.solid) / a.feather)).clip(0, 255)
sel = (al > 0) & cv_ & (new > al)
al2 = al.copy(); al2[sel] = new[sel]; im[:, :, 3] = al2.round().astype(np.uint8); cv2.imwrite(fp, im)
P['notes'] = P.get('notes', '') + f' | chunk371 solidify solid={a.solid} feather={a.feather} n={int(sel.sum())}'
json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
rep = {'part': a.part, 'changed_px': int(sel.sum()), 'a128_before': int((al >= 128).sum()), 'a128_after': int((al2 >= 128).sum()),
       'skipped_uncovered': int(((al > 0) & ~cov[oy:oy + h, ox:ox + w] & (new > al)).sum())}
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
