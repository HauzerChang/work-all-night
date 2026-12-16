#!/usr/bin/env python3
"""chunk427:兩份 layers 的 setup 合成差(manifest z 大 = 後;α-over)。只改 front(α≥250 前件下)的修補應 0px。
python tools/mesh_gen/s4_setup_composite_diff.py <layersA> <layersB> [--tol 2]"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4_ridge_ghost import canvas, W0, H0


def comp(L):
    man = json.load(open(os.path.join(L, 'manifest.json'))); out = np.zeros((H0, W0, 4), np.float32)
    for p in sorted(man['parts'], key=lambda p: -p['z']):
        c = canvas(L, p).astype(np.float32) / 255; a = c[..., 3:]
        out[..., :3] = c[..., :3] * a + out[..., :3] * (1 - a); out[..., 3:] = a + out[..., 3:] * (1 - a)
    return out * 255


ap = argparse.ArgumentParser(); ap.add_argument('A'); ap.add_argument('B'); ap.add_argument('--tol', type=float, default=2); a = ap.parse_args()
d = np.abs(comp(a.A) - comp(a.B)).max(2)
print(json.dumps(dict(px=int((d > a.tol).sum()), max=round(float(d.max()), 2))))
