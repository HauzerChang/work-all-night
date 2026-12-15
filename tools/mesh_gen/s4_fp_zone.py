#!/usr/bin/env python3
"""chunk418 (f2):AC-fp 足跡排除共用模組 —— 把 chunk414/416/417 的「手動裁決」做進 AC3g / AC14u / AC14d。
背景:移除懸浮碎屑(s4_island_scan clear)會讓 α 幾何閘報假回歸(碎屑本身被移除 = 新透明縫 / closure 縮小使底墊重分類)。
裁決規則(chunk414):若候選相對 REF 的合成 α 變化 *全部* 在被移除件(--fp-src)的渲染足跡(+1px)內 → 足跡內回歸 = 碎屑本身。
本模組自動驗證「歸因」;「這塊是碎屑而非口袋塞子」仍是語意決策(chunk418 r2:環帶不透明比例 debris 0.40–0.89 vs
塞子 0.41/0.58 完全重疊,幾何無法判)→ 由 build 以 --fp-src 明示宣告(寫進 rig README),閘只負責驗證歸因。
有效條件(valid):
  a_out == 0      候選 vs REF 合成 |Δα|≥th 全在 fp 內(任一動畫/幀 cfg 不同、他件被改 → 失效,退回原閘)
  fp_px_max ≤ cap 每幀未膨脹足跡 ≤ --fp-max(預設 600;416/417 碎屑最大 ~260;防宣告整件被侵蝕)
  b_out == 0      (chunk419)足跡外合成 α≥128 二值翻轉數 —— 所有閘都在 128 二值化,|Δα|<64 但跨 128 的小變化
                  (chunk419 P11c:1184 翻轉、Δmax 50)a_out 看不到,會被各閘的足跡歸因吞掉 → 必須另驗。
失效時各閘退回原始判定(raw),並在 json 的 fp.reason 說明。"""
import glob, hashlib, json, os, tempfile, cv2, numpy as np

def frames(d):
    fs = sorted(glob.glob(f'{d}/f[0-9][0-9].png') + glob.glob(f'{d}/f[0-9][0-9][0-9].png'))
    return [os.path.basename(p)[:-4] for p in fs]

def footprint(ref, cand, srcs, th=64, fp_max=600):
    # chunk418:dense_gate 對每個底墊件(~17)各呼叫一次 underlay_leak → 足跡以 (ref,cand,srcs,th,幀 mtime) 快取到 tmp
    srcs = [s for s in (srcs.split(',') if isinstance(srcs, str) else srcs) if s]
    fs = frames(cand); key = json.dumps(['v419b', os.path.abspath(ref), os.path.abspath(cand), srcs, th] +
                                        [os.path.getmtime(f'{d}/{f}.png') for d in (ref, cand) for f in fs[:1] + fs[-1:] if os.path.exists(f'{d}/{f}.png')])
    cp = os.path.join(tempfile.gettempdir(), 's4_fpz_' + hashlib.md5(key.encode()).hexdigest() + '.npz')
    if os.path.exists(cp):
        z = np.load(cp, allow_pickle=True); meta = json.loads(str(z['meta']))
        meta['masks'] = {f: z['m'][i] for i, f in enumerate(meta['order'])}; meta.pop('order')
        reason = _reason(meta['a_out'], meta['b_out'], meta['fp_px_max'], fp_max)
        meta.update(valid=reason == 'ok', reason=reason, fp_max=fp_max); return meta
    r = _footprint(ref, cand, srcs, th, fp_max)
    if r.get('masks'):
        order = list(r['masks']); meta = {k: v for k, v in r.items() if k != 'masks'}; meta['order'] = order
        np.savez_compressed(cp, m=np.array([r['masks'][f] for f in order]), meta=json.dumps(meta))
    return r

def _reason(a_out, b_out, fpx, fp_max):
    if a_out: return 'a_out>0(足跡外合成 α 有變 → 非純移除)'
    if b_out: return 'b_out>0(足跡外合成 α 跨 128 翻轉 → 非純移除)'
    return 'ok' if fpx <= fp_max else f'fp_px_max {fpx} > {fp_max}'

def _footprint(ref, cand, srcs, th, fp_max):
    masks, a_out, b_out, fpx, per = {}, 0, 0, 0, []
    for f in frames(cand):
        ar = cv2.imread(f'{ref}/{f}.png', -1); ac = cv2.imread(f'{cand}/{f}.png', -1)
        if ar is None: return dict(valid=False, reason=f'REF 缺幀 {f}', masks={}, srcs=srcs)
        raw = np.zeros(ar.shape[:2], bool)
        for s in srcs:
            sr, sc = cv2.imread(f'{ref}/slots/{f}_{s}.png', -1), cv2.imread(f'{cand}/slots/{f}_{s}.png', -1)
            if sr is not None: raw |= (sr[..., 3].astype(int) - (0 if sc is None else sc[..., 3].astype(int))) > 0
        fp = cv2.dilate(raw.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        out = int(((np.abs(ar[..., 3].astype(int) - ac[..., 3].astype(int)) >= th) & ~fp).sum())
        bo = int((((ar[..., 3] >= 128) != (ac[..., 3] >= 128)) & ~fp).sum())
        a_out += out; b_out += bo; fpx = max(fpx, int(raw.sum())); masks[f] = fp; per.append([f, int(raw.sum()), out, bo])
    reason = _reason(a_out, b_out, fpx, fp_max)
    return dict(valid=reason == 'ok', reason=reason, a_out=a_out, b_out=b_out, fp_px_max=fpx, fp_max=fp_max, srcs=srcs, masks=masks,
                per_frame=per)

def public(z):
    return {k: v for k, v in z.items() if k not in ('masks', 'per_frame')}
