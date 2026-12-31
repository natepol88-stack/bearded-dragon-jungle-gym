"""Turns an STL exported from SolidWorks so it sits the right way up on the print bed.

usage: python orient_for_print.py exported.STL print_ready.stl [up axis: x or y] [copies]
"""
import sys
from pathlib import Path

import numpy as np

src, dst = map(Path, sys.argv[1:3])
up = sys.argv[3] if len(sys.argv) > 3 else "x"
copies = int(sys.argv[4]) if len(sys.argv) > 4 else 1
order = {"x": [1, 2, 0], "y": [2, 0, 1]}[up]  # cyclic axis swaps are pure rotations

raw = src.read_bytes()
rec = np.frombuffer(raw[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]).copy()
assert len(rec) == int.from_bytes(raw[80:84], "little"), "expected a binary STL"
rec["n"] = rec["n"][:, order]
v = rec["v"][:, :, order]
rec["v"] = v - v.min((0, 1))
step = np.ptp(rec["v"][:, :, 0]) + 8
parts = []
for i in range(copies):
    c = rec.copy()
    c["v"][:, :, 0] += i * step
    parts.append(c)
rec = np.concatenate(parts)
dst.write_bytes(b"Fury jungle gym".ljust(80, b"\0") + len(rec).to_bytes(4, "little") + rec.tobytes())
print(dst.name, "size on bed (mm):", np.ptp(rec["v"].reshape(-1, 3), axis=0).round(1))
