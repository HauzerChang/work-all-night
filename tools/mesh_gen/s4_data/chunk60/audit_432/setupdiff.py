# setup 合成差:python setupdiff.py <layersA> <layersB>
import sys, json, os, numpy as np; sys.path.insert(0, 'tools/mesh_gen')
from s4_crack_reown_fix import order, comp_upto
A, B = sys.argv[1:3]
ca = comp_upto(A, order(json.load(open(A + '/manifest.json'))), None); cb = comp_upto(B, order(json.load(open(B + '/manifest.json'))), None)
d = np.abs(np.round(ca) - np.round(cb)).max(-1); print('setup_diff_px', int((d > 1).sum()), 'max', float(d.max()))
