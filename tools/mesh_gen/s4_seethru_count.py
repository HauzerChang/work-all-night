#!/usr/bin/env python3
"""chunk428:渲染幀「內部透底」像素數 —— α<thr 且被 α≥thr 包圍(填洞後在內)的像素;兩組 fr 比較。
# ⚠️ chunk430:非 PMA 渲染的 canvas α = a_s²+a_d(1−a_s),AA 邊疊在不透明件上也會 <200 → 絕對透底量請用 PMA=1 渲染(見 knowledge/s4-seethru-alpha-artifact.md)
python tools/mesh_gen/s4_seethru_count.py <frA_dir> <frB_dir> [--thr 200] [--minarea 0]"""
import argparse, glob, json, os
import cv2, numpy as np


def inner(a, thr):
    m = (a >= thr).astype(np.uint8); h, w = m.shape; ff = m.copy(); msk = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, msk, (0, 0), 2)  # 外部背景 = 2
    return (ff == 0)  # 不可達外部的非實心像素


ap = argparse.ArgumentParser(); ap.add_argument('A'); ap.add_argument('B'); ap.add_argument('--thr', type=int, default=200); a = ap.parse_args()
ra, rb = [], []
for f in sorted(glob.glob(os.path.join(a.A, 'f*.png'))):
    g = os.path.join(a.B, os.path.basename(f))
    ra.append(int(inner(cv2.imread(f, -1)[..., 3], a.thr).sum())); rb.append(int(inner(cv2.imread(g, -1)[..., 3], a.thr).sum()))
print(json.dumps(dict(n=len(ra), A_sum=sum(ra), B_sum=sum(rb), A_max=max(ra), B_max=max(rb), B_worse_frames=sum(b > x for x, b in zip(ra, rb)))))
