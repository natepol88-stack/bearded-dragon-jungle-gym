"""Checks the exported STL: watertight, bodies, overhangs (print up = +Z), FURY engraving."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parents[1] / "STL" / "Fury_Jungle_Gym.STL"
raw = path.read_bytes()
n = int.from_bytes(raw[80:84], "little")
assert len(raw) == 84 + 50 * n, "expected a binary STL"
rec = np.frombuffer(raw[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
v = rec["v"].astype(float)
keys, idx = np.unique(np.round(v.reshape(-1, 3), 3), axis=0, return_inverse=True)
f = idx.reshape(-1, 3)
f, v = (a[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])] for a in (f, v))
print("triangles", n, "| min", v.min((0, 1)).round(2), "| max", v.max((0, 1)).round(2))

edges = Counter()
for a, b in ((0, 1), (1, 2), (2, 0)):
    edges.update(zip(f[:, a].tolist(), f[:, b].tolist()))
bad = sum(1 for (a, b), c in edges.items() if edges.get((b, a), 0) != c)
print("open or mismatched edges:", bad)

parent = list(range(len(keys)))
def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]; i = parent[i]
    return i
for a, b, c in f.tolist():
    parent[find(a)] = find(b); parent[find(b)] = find(c)
root = np.array([find(a) for a in f[:, 0].tolist()])
vol = np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])) / 6
print("total volume mm3", round(vol.sum(), 1))
for r in np.unique(root):
    m = root == r
    print("  shell volume", round(vol[m].sum(), 1), "size", np.ptp(v[m].reshape(-1, 3), axis=0).round(1))

nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
area = np.linalg.norm(nrm, axis=1) / 2
nz = nrm[:, 2] / np.maximum(2 * area, 1e-12)
c = v.mean(1)
over = (nz < -np.sin(np.radians(46))) & (v[:, :, 2].max(1) > .01)
print("overhang > 46 deg, mm2:", round(area[over].sum(), 1), "| centres:", np.unique(c[over].round(-1), axis=0).tolist())
floor = (nz > .999) & (abs(c[:, 2] - 238) < .01) & (c[:, 1] > 130) & (c[:, 0] > 120)
p = v[floor].reshape(-1, 3)
print("engraving floor area mm2:", round(area[floor].sum(), 1), "x", p[:, 0].min().round(1), p[:, 0].max().round(1), "y", p[:, 1].min().round(1), p[:, 1].max().round(1))
A, V = area.sum(), vol.sum()
shell = min(A * 1.2, V)
print("filament estimate g (1.2 mm skin, 15% infill, PETG):", round((shell + .15 * (V - shell)) * 1.27e-3))
