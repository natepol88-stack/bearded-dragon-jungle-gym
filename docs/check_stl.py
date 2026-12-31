"""Checks every STL in STL/: closed mesh, number of bodies, and overhangs (print up = +Z)."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np


def check(path):
    raw = path.read_bytes()
    n = int.from_bytes(raw[80:84], "little")
    assert len(raw) == 84 + 50 * n, "expected a binary STL"
    v = np.frombuffer(raw[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])["v"].astype(float)
    keys, idx = np.unique(np.round(v.reshape(-1, 3), 3), axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f, v = f[ok], v[ok]
    edges = Counter()
    for a, b in ((0, 1), (1, 2), (2, 0)):
        edges.update(zip(f[:, a].tolist(), f[:, b].tolist()))
    bad = sum(1 for (a, b), c in edges.items() if edges.get((b, a), 0) != c)
    parent = list(range(len(keys)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in f.tolist():
        parent[find(a)] = find(b)
        parent[find(b)] = find(c)
    bodies = len({find(a) for a in f[:, 0].tolist()})
    volume = np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6000
    nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    size = np.linalg.norm(nrm, axis=1)
    over = (nrm[:, 2] / np.maximum(size, 1e-12) < -np.sin(np.radians(46))) & (v[:, :, 2].max(1) > 0.01)
    print(f"{path.name}: size {np.ptp(v.reshape(-1, 3), axis=0).round(1)} mm, {bodies} body(ies), "
          f"{volume:.1f} cm3, bad edges {bad}, overhang past 46 deg {size[over].sum() / 2:.0f} mm2")


paths = sys.argv[1:] or sorted((Path(__file__).parents[1] / "STL").glob("*.stl"))
for p in paths:
    check(Path(p))
