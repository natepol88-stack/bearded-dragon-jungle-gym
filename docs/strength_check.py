"""Finite element strength check of the deck and ramp (thin-shell model, linear elastic).

Walls are flat 4-node shells. Rungs, rounds and the engraving are left out, the floor can only push
up, there is no friction, and the back rests only on the leveling shoes, so results lean cautious.
It does not check buckling, tipping, heat or impacts, and stays within the 2 kg load limit.
usage: python strength_check.py [deck|ramp|test] [mesh size in mm] [load case number, default all]
"""
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

E, NU, RHO = 1500.0, 0.38, 1.27e-6  # MPa, -, kg/mm3 (cautious values for printed PETG)
G9 = 9.81
GP = [(a, b) for a in (-3**-.5, 3**-.5) for b in (-3**-.5, 3**-.5)]
XI, ET = np.array([-1, 1, 1, -1.]), np.array([-1, -1, 1, 1.])


def shape(a, b):
    n = (1 + a * XI) * (1 + b * ET) / 4
    return n, np.array([XI * (1 + b * ET), ET * (1 + a * XI)]) / 4


class Model:
    def __init__(self):
        self.ids, self.xyz, self.quads, self.t = {}, [], [], []

    def node(self, p):
        k = tuple(np.round(p, 2))
        if k not in self.ids:
            self.ids[k] = len(self.xyz)
            self.xyz.append(p)
        return self.ids[k]

    def patch(self, f, us, vs, t, keep=lambda u, v: True):
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                if keep((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2):
                    c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                    self.quads.append([self.node(np.array(f(us[a], vs[b]), float)) for a, b in c])
                    self.t.append(t)

    def element(self, q, t):
        P = self.X[q]
        ex = P[1] + P[2] - P[0] - P[3]
        ex /= np.linalg.norm(ex)
        ez = np.cross(P[2] - P[0], P[3] - P[1])
        ez /= np.linalg.norm(ez)
        R = np.array([ex, np.cross(ez, ex), ez])
        x = (P - P.mean(0)) @ R[:2].T
        D = E / (1 - NU**2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
        Gs = E / 2 / (1 + NU)
        I = lambda k: 6 * np.arange(4) + k

        def mats(a, b):
            n, dn = shape(a, b)
            J = dn @ x
            d = np.linalg.solve(J, dn)
            Bm, Bb = np.zeros((3, 24)), np.zeros((3, 24))
            Bm[0, I(0)] = d[0]; Bm[1, I(1)] = d[1]; Bm[2, I(0)] = d[1]; Bm[2, I(1)] = d[0]
            Bb[0, I(4)] = d[0]; Bb[1, I(3)] = -d[1]; Bb[2, I(4)] = d[1]; Bb[2, I(3)] = -d[0]
            return n, J, Bm, Bb

        def cov(a, b, r):  # covariant shear strain, sampled for the MITC4 element
            n, dn = shape(a, b)
            s = np.zeros(24)
            tang = dn[r] @ x
            s[I(2)] = dn[r]; s[I(4)] = n * tang[0]; s[I(3)] = -n * tang[1]
            return s

        s1, s2, s3, s4 = cov(0, -1, 0), cov(0, 1, 0), cov(-1, 0, 1), cov(1, 0, 1)
        B0 = mats(0, 0)[2]
        K = np.zeros((24, 24))
        area = 0
        for a, b in GP:
            n, J, Bm, Bb = mats(a, b)
            Bm[2] = B0[2]
            w = np.linalg.det(J)
            area += w
            Bs = np.linalg.solve(J, np.array([(1 - b) / 2 * s1 + (1 + b) / 2 * s2, (1 - a) / 2 * s3 + (1 + a) / 2 * s4]))
            K += w * (t * Bm.T @ D @ Bm + t**3 / 12 * Bb.T @ D @ Bb + 5 / 6 * Gs * t * Bs.T @ Bs)
        # weak spring tying each in-plane twist to the wall's own rotation, so it never acts as a ground
        spin = np.zeros(24)
        spin[I(1)], spin[I(0)] = B0[0, I(0)] / 2, -B0[1, I(1)] / 2
        for k in I(5):
            d = -spin
            d[k] += 1
            K += 1e-3 * E * t * area / 4 * np.outer(d, d)
        T = np.kron(np.eye(8), R)
        return T.T @ K @ T, area, R, T, B0, mats(0, 0)[3], D

    def build(self):
        self.X = np.array(self.xyz)
        self.el = [self.element(q, t) for q, t in zip(self.quads, self.t)]
        dof = np.array([[6 * n + k for n in q for k in range(6)] for q in self.quads])
        self.dof = dof
        n = 6 * len(self.X)
        self.K = sp.csr_matrix((np.array([e[0] for e in self.el]).ravel(), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), (n, n))
        self.grav = np.zeros(n)
        for q, t, e in zip(self.quads, self.t, self.el):
            self.grav[[6 * k + 1 for k in q]] -= RHO * G9 * t * e[1] / 4
        self.mass = -self.grav.sum() / G9

    def solve(self, F, floor, fixed):
        """floor: nodes that may only be pushed up. fixed: dofs held at zero."""
        F = F + self.grav
        act = set(floor)
        for _ in range(60):
            hold = np.array(sorted(set(fixed) | {6 * n + 1 for n in act}))
            free = np.setdiff1d(np.arange(len(F)), hold)
            u = np.zeros(len(F))
            u[free] = sla.spsolve(self.K[free][:, free].tocsc(), F[free])
            r = self.K @ u - F
            off = {n for n in act if r[6 * n + 1] < -1e-6}
            on = {n for n in set(floor) - act if u[6 * n + 1] < -1e-6}
            if not off and not on:
                break
            act = (act - off) | on
        else:
            raise RuntimeError("contact did not settle")
        return u, {n: r[6 * n + 1] for n in act}

    def stress(self, u):
        vm, sx = [], []
        for d, t, (_, _, R, T, Bm, Bb, D) in zip(self.dof, self.t, self.el):
            ul = T @ u[d]
            m, b = D @ Bm @ ul, t / 2 * D @ Bb @ ul
            v = x = 0
            for s in (m + b, m - b):
                v = max(v, (s[0]**2 + s[1]**2 - s[0] * s[1] + 3 * s[2]**2)**.5)
                S = R[:2].T @ np.array([[s[0], s[2]], [s[2], s[1]]]) @ R[:2]
                x = max(x, S[0, 0])
            vm.append(v); sx.append(x)
        return np.array(vm), np.array(sx)

    def press(self, at, kg, direction=(0, -1, 0), size=30, where=None):
        X = self.X
        near = (abs(X - np.array(at)) <= size / 2 + .1).all(1)
        if where is not None:
            near &= where(X)
        n = np.flatnonzero(near)
        assert len(n), at
        F = np.zeros(6 * len(X))
        for k, c in enumerate(direction):
            F[6 * n + k] += c * kg * G9 / len(n)
        return F


def grid(h, *stops):
    out = [stops[0]]
    for a, b in zip(stops, stops[1:]):
        out += list(np.linspace(a, b, max(1, int(np.ceil((b - a) / h - 1e-9))) + 1)[1:])
    return np.array(out)


def deck(h, post=150):
    """post: x of the inner edge of the upright beside the front opening (wall face is at 115)."""
    m = Model()
    xs, zs = grid(h, 116.2, post, 237.5), grid(h, 1.2, 22, 115, 238)
    lo, hi = grid(h, 0, 10, 30, 114, 124, 158, 163.5), grid(h, 163.5, 171)
    ys = np.concatenate([lo, hi[1:]])

    def door(z, y):
        return 22 < z < 115 and (y < 60 or y < 60 + max(0, 40**2 - max(62 - z, z - 75, 0)**2)**.5)

    def front(x, y):
        return x < post or y > 124 or y < 30 - 20 * (x - post) / (240 - post)
    m.patch(lambda z, y: (116.2, y, z), zs, lo, 2.4, lambda z, y: not door(z, y))
    m.patch(lambda x, z: (x, 163.5, z), xs, zs, 3.0)
    m.patch(lambda x, y: (x, y, 1.2), xs, ys, 2.4)
    m.patch(lambda x, y: (x, y, 238), xs, ys, 4.0, front)
    m.patch(lambda z, y: (237.5, y, z), zs, ys[ys >= 157.9], 5.0)
    m.build()
    X = m.X
    y0 = X[:, 1] < .01
    shoe = (X[:, 2] < 1.3) & ((X[:, 0] < 143) | (X[:, 0] > 211))
    floor = np.flatnonzero(y0 & ((X[:, 2] > 150) | shoe))
    c = lambda x, z: int(np.argmin(((X - [x, 0, z])**2).sum(1)))
    fixed = [6 * c(116.2, 238), 6 * c(116.2, 238) + 2, 6 * c(116.2, 1.2)]
    top = lambda X: abs(X[:, 1] - 163.5) < .1
    return m, floor, fixed, {
        "deck middle": m.press((177, 163.5, 120), 1, where=top),
        "outer edge, middle": m.press((237, 163.5, 120), 1, where=top),
        "outer front corner": m.press((237, 163.5, 238), 1, where=top),
        "outer back corner": m.press((237, 163.5, 2), 1, where=top)}


def ramp(h):
    m = Model()
    s = lambda z: 144.5 if z <= 54.5 else 144.5 - .76757 * (z - 54.5)
    zs, xs = grid(h, 1.2, 13, 54.5, 125, 151.2, 239), grid(h, 1.2, 114.6)
    fr = np.linspace(0, 1, int(144 / h) + 1)
    m.patch(lambda z, f: (1.2, f * s(z), z), zs, fr, 2.4)
    m.patch(lambda z, d: (1.2, s(z) + d, z), zs, np.linspace(0, 9, 3), 2.4)
    m.patch(lambda x, z: (x, s(z), z), xs, zs, 3.0)
    m.patch(lambda x, f: (x, f * s(151.2), 151.2), xs, fr, 2.4)
    m.patch(lambda x, d: (x, 144.5 + d, 1.2), xs, np.linspace(0, 9, 3), 2.4)
    for z, y in ((13, 128), (125, 70)):  # stiffening ribs that end in the hooks
        m.patch(lambda x, f: (x, y + f * (s(z) - y), z), xs[1:], np.linspace(0, 1, 4), 6.0)
    m.build()
    X = m.X
    y0 = X[:, 1] < .01
    toe = (X[:, 2] > 238.9) & (abs(X[:, 1] - s(239)) < .01)
    hook = np.array([int(np.argmin(((X - [114.6, y, z])**2).sum(1))) for z, y in ((13, 128), (125, 70))])
    floor = np.concatenate([np.flatnonzero((y0 & ((X[:, 2] > 150) | (X[:, 2] < 31))) | toe), hook])
    fixed = [6 * hook[0], 6 * hook[1], 6 * hook[0] + 2]
    return m, np.unique(floor), fixed, {
        "landing middle": m.press((58, 144.5, 30), 1, where=lambda X: abs(X[:, 1] - 144.5) < .1),
        "landing front inner edge": m.press((110, 144.5, 54), 1, size=34),
        "ramp, inner edge": m.press((110, s(90), 90), 1),
        "ramp middle": m.press((58, s(100), 100), 1),
        "lower ramp, inner edge": m.press((110, s(200), 200), 1)}


def test():
    a, q = 100.0, 0.01
    m = Model()
    g = np.linspace(0, a, 21)
    m.patch(lambda x, z: (x, 0, z), g, g, 3.0)
    m.build()
    m.grav[:] = 0
    X = m.X
    edge = np.flatnonzero((X[:, [0, 2]] < .01).any(1) | (X[:, [0, 2]] > a - .01).any(1))
    F = np.zeros(6 * len(X))
    for qd, e in zip(m.quads, m.el):
        F[[6 * k + 1 for k in qd]] -= q * e[1] / 4
    w = -m.solve(F, [], [6 * n + k for n in edge for k in range(6)])[0][1::6].min()
    ref = .001265 * q * a**4 / (E * 27 / 12 / (1 - NU**2))
    print(f"clamped plate: {w:.4f} mm, textbook {ref:.4f} mm ({100 * (w / ref - 1):+.1f}%)")
    m = Model()
    m.patch(lambda x, y: (x, y, 0), np.linspace(0, 100, 21), np.linspace(0, 10, 3), 4.0)
    m.build()
    m.grav[:] = 0
    X = m.X
    F = np.zeros(6 * len(X))
    tip = np.flatnonzero(X[:, 0] > 99.9)
    F[6 * tip + 1] = -5 / len(tip)
    w = -m.solve(F, [], [6 * n + k for n in np.flatnonzero(X[:, 0] < .01) for k in range(6)])[0][1::6].min()
    ref = 5 * 100**3 / 3 / E / (4 * 1000 / 12)
    print(f"cantilever in its own plane: {w:.3f} mm, textbook {ref:.3f} mm ({100 * (w / ref - 1):+.1f}%)")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "deck"
    h = float(sys.argv[2]) if len(sys.argv) > 2 else 6
    if what == "test":
        test()
    else:
        m, floor, fixed, cases = {"deck": deck, "ramp": ramp}[what](h)
        print(f"{what}: {len(m.quads)} shells at {h} mm, model mass {m.mass * 1000:.0f} g")
        only = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        for i, (name, F) in enumerate(cases.items(), 1):
            if only and i != only:
                continue
            for kg in (0.6, 2):
                u, r = m.solve(F * kg, floor, fixed)
                vm, sx = m.stress(u)
                print(f"  {name:26s} {kg} kg: moves {abs(u.reshape(-1, 6)[:, :3]).max():5.2f} mm, "
                      f"peak stress {vm.max():5.1f} MPa, pull across layers {sx.max():5.1f} MPa, floor points in contact {len(r)}")
