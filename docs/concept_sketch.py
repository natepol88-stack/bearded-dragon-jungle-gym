"""Draws docs/images/concept-sketch.png. All model dimensions in mm."""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Rectangle

# x: ramp foot to landing, y: ramp side to deck side, z: up
FOOT = 240      # square footprint
DECK_Z = 165    # deck surface
LAND_Z = 130    # landing surface
RUN = 170       # horizontal ramp run
LANE = 115      # ramp width
T = 6           # panel thickness
TANK_Z = 381    # 15 in
IN = 25.4
ANG = math.atan2(LAND_Z - T, RUN)

WOOD, DECK, RAMP, RUNG = (.80, .66, .47), (.55, .70, .50), (.88, .74, .54), (.55, .40, .26)
parts = []


def prism(poly, axis, a, b, color):
    """Convex polygon extruded from a to b along axis ('y': poly is xz, 'z': xy)."""
    def p3(u, v, w):
        return (u, w, v) if axis == "y" else (u, v, w)
    lo, hi = [p3(u, v, a) for u, v in poly], [p3(u, v, b) for u, v in poly]
    faces = [lo, hi] + [[lo[i], lo[i - 1], hi[i - 1], hi[i]] for i in range(len(poly))]
    parts.extend((np.array(f, float), color) for f in faces)


def box(x0, x1, y0, y1, z0, z1, color):
    prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", z0, z1, color)


def ramp_z(x):
    return T + x * math.tan(ANG)


RUNGS = [18 + i * 19.8 for i in range(8)]
box(0, FOOT, 0, FOOT, 0, T, WOOD)                                   # base
box(0, T, LANE, FOOT, T, DECK_Z - T, WOOD)                          # front wall
box(FOOT - T, FOOT, LANE, FOOT, T, DECK_Z - T, WOOD)                # back wall, deck half
box(FOOT - T, FOOT, 0, LANE, T, LAND_Z - T, WOOD)                   # back wall, landing half
box(RUN, FOOT - T, LANE, LANE + T, T, DECK_Z - T, WOOD)             # riser
prism([(0, T), (RUN, LAND_Z), (RUN, LAND_Z - 8), (11, T)], "y", 0, LANE, RAMP)
box(RUN, FOOT, 0, LANE, LAND_Z - T, LAND_Z, RAMP)                   # landing
for x in RUNGS:
    prism([(x, ramp_z(x)), (x + 5, ramp_z(x + 5)), (x + 2, ramp_z(x + 5) + 5),
           (x - 3, ramp_z(x) + 5)], "y", 8, LANE, RUNG)
for x in (190, 212):
    box(x, x + 5, 8, LANE, LAND_Z, LAND_Z + 5, RUNG)
box(0, FOOT, LANE, FOOT, DECK_Z - T, DECK_Z, DECK)                  # deck
for x in range(20, 230, 25):
    box(x, x + 5, LANE + 8, FOOT - 8, DECK_Z, DECK_Z + 3, RUNG)
box(0, FOOT, FOOT - 6, FOOT, DECK_Z, DECK_Z + 10, DECK)             # deck curbs
box(0, 6, LANE, FOOT, DECK_Z, DECK_Z + 10, DECK)
box(FOOT - 6, FOOT, LANE, FOOT, DECK_Z, DECK_Z + 10, DECK)
box(FOOT - 6, FOOT, 0, LANE, LAND_Z, LAND_Z + 10, RAMP)
prism([(0, T), (RUN, LAND_Z), (FOOT, LAND_Z), (FOOT, LAND_Z + 10), (RUN, LAND_Z + 10),
       (0, T + 10)][0:2] + [(RUN, LAND_Z + 10), (0, T + 10)], "y", 0, 6, RAMP)
box(RUN, FOOT, 0, 6, LAND_Z, LAND_Z + 10, RAMP)


def render(az, el=28, s=4, pad=14):
    a, e = math.radians(az), math.radians(el)
    view = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.array([-math.sin(a), math.cos(a), 0])
    up = np.cross(view, right)
    allp = np.vstack([p for p, _ in parts])
    u0, v1 = (allp @ right).min() - pad, (allp @ up).max() + pad
    w = int(((allp @ right).max() + pad - u0) * s)
    h = int((v1 - (allp @ up).min() + pad) * s)
    zb, img = np.full((h, w), -1e9), np.ones((h, w, 3))
    light = np.array([math.cos(a + .7) * .5, math.sin(a + .7) * .5, .8])
    light /= np.linalg.norm(light)
    lines = []
    for p, c in parts:
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n = n / np.linalg.norm(n)
        shade = .55 + .45 * abs(n @ light)
        q = np.c_[(p @ right - u0) * s, (v1 - p @ up) * s, p @ view]
        lines.append(q)
        for i in range(1, len(q) - 1):
            A, B, C = q[0], q[i], q[i + 1]
            x0, x1 = int(max(min(A[0], B[0], C[0]), 0)), int(min(max(A[0], B[0], C[0]) + 1, w - 1))
            y0, y1 = int(max(min(A[1], B[1], C[1]), 0)), int(min(max(A[1], B[1], C[1]) + 1, h - 1))
            d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
            if abs(d) < 1e-6 or x1 < x0 or y1 < y0:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            l0 = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
            l1 = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
            l2 = 1 - l0 - l1
            z = l0 * A[2] + l1 * B[2] + l2 * C[2]
            m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (z > zb[y0:y1 + 1, x0:x1 + 1])
            zb[y0:y1 + 1, x0:x1 + 1][m] = z[m]
            img[y0:y1 + 1, x0:x1 + 1][m] = np.array(c) * shade
    for q in lines:
        for i in range(len(q)):
            A, B = q[i - 1], q[i]
            k = int(max(abs(B[0] - A[0]), abs(B[1] - A[1]))) + 2
            P = A + (B - A) * np.linspace(0, 1, k)[:, None]
            xi, yi = P[:, 0].astype(int), P[:, 1].astype(int)
            ok = (xi > 0) & (yi > 0) & (xi < w - 1) & (yi < h - 1)
            xi, yi, z = xi[ok], yi[ok], P[ok, 2]
            v = z > zb[yi, xi] - 1.5
            for dx, dy in ((0, 0), (1, 0), (0, 1)):
                img[yi[v] + dy, xi[v] + dx] = (.18, .15, .13)

    def project(x, y, z):
        p = np.array([x, y, z], float)
        return (p @ right - u0) * s, (v1 - p @ up) * s
    return img, project


INK, RED = "#26221f", "#b3261e"


def dim(ax, a, b, text, off=(0, 0), color=INK):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=color, lw=1.3))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha="center",
            va="center", fontsize=11, color=color,
            bbox=dict(fc="white", ec="none", pad=1.5))


def note(ax, proj, pt, xytext, text):
    ax.annotate(text, proj(*pt), xytext, textcoords="axes fraction", fontsize=11, color=INK,
                ha="center", va="center", bbox=dict(fc="white", ec="#999", boxstyle="round,pad=.3"),
                arrowprops=dict(arrowstyle="-", color=INK, lw=1))


fig, axs = plt.subplots(2, 2, figsize=(16, 13.6))
fig.subplots_adjust(left=.03, right=.97, top=.885, bottom=.03, wspace=.06, hspace=.16)
fig.suptitle("Bearded Dragon Jungle Gym: concept sketch", fontsize=22, fontweight="bold", color=INK, y=.975)
fig.text(.5, .933, "Not a SolidWorks model yet. Dimensions may change before modelling.", ha="center",
         fontsize=12.5, color="#666")

ax = axs[0, 0]
img, pr = render(-128)
ax.imshow(img)
ax.set_title("Ramp side", fontsize=15, color=INK, pad=26)
note(ax, pr, (70, 50, ramp_z(70)), (.13, .72), "Ramp with\nraised rungs")
note(ax, pr, (225, 40, LAND_Z), (.86, .33), "Landing")
note(ax, pr, (120, 190, DECK_Z), (.42, 1.0), "Basking deck")

ax = axs[0, 1]
img, pr = render(128)
ax.imshow(img)
ax.set_title("Hide side", fontsize=15, color=INK, pad=26)
note(ax, pr, (110, FOOT, 60), (.42, .03), "Open side:\nwalk-in hide under the deck")
note(ax, pr, (130, FOOT, DECK_Z + 8), (.62, 1.0), "Low curb on deck edges")
for ax in axs[0]:
    ax.axis("off")

# side view with the lamp
ax = axs[1, 0]
ax.set_title("Side view in the tank", fontsize=15, color=INK)
ax.add_patch(Rectangle((-45, -9), 330, 9, fc="#cfc7ba", ec=INK))
ax.plot([-45, 285], [TANK_Z] * 2, color=INK, lw=3)
ax.text(-42, TANK_Z - 14, "Tank top / lamp, 15 in", fontsize=11, color=INK)
ax.add_patch(Polygon([(80, TANK_Z), (160, TANK_Z), (142, TANK_Z + 42), (98, TANK_Z + 42)], fc="#333", ec=INK))
ax.add_patch(Polygon([(80, TANK_Z), (160, TANK_Z), (205, DECK_Z), (35, DECK_Z)], fc="#f6c945", alpha=.22, ec="none"))
ax.add_patch(Rectangle((0, 0), FOOT, T, fc=WOOD, ec=INK))
ax.add_patch(Rectangle((0, T), T, DECK_Z - 2 * T, fc=WOOD, ec=INK))
ax.add_patch(Rectangle((FOOT - T, T), T, DECK_Z - 2 * T, fc=WOOD, ec=INK))
ax.add_patch(Rectangle((0, DECK_Z - T), FOOT, T, fc=DECK, ec=INK))
ax.add_patch(Polygon([(0, T), (RUN, LAND_Z), (FOOT, LAND_Z), (FOOT, LAND_Z - T), (RUN, LAND_Z - 8), (11, T)], fc=RAMP, ec=INK))
for x in RUNGS:
    ax.add_patch(Polygon([(x, ramp_z(x)), (x + 5, ramp_z(x + 5)), (x + 2, ramp_z(x + 5) + 5), (x - 3, ramp_z(x) + 5)], fc=RUNG, ec=INK, lw=.6))
dim(ax, (120, DECK_Z), (120, TANK_Z), f"{(TANK_Z - DECK_Z) / IN:.1f} in to lamp", color=RED)
dim(ax, (262, 0), (262, DECK_Z), f"{DECK_Z / IN:.1f} in", (24, 0))
dim(ax, (212, 0), (212, LAND_Z - T), f"{LAND_Z / IN:.1f} in", (0, -14))
dim(ax, (0, -24), (FOOT, -24), f"{FOOT / IN:.1f} in", (0, 0))
ax.text(62, 28, f"{math.degrees(ANG):.0f}° ramp", fontsize=11, color=INK)
ax.set_xlim(-50, 310); ax.set_ylim(-42, 432)

# plan at the owner's estimated size; model x runs front to back, model y runs left to right
ax = axs[1, 1]
ax.set_title("Top view in the tank, him to scale (about 16 in long)", fontsize=15, color=INK)
DEPTH, TILE, X0, W0, W1 = 17 * IN, 11 * IN, 115, -150, 400
ax.add_patch(Rectangle((W0, 0), W1 - W0, TILE, fc="#e2dbcf", ec="none"))
ax.add_patch(Rectangle((W0, TILE), W1 - W0, DEPTH - TILE, fc="#8a7a5c", alpha=.55, ec="none"))
ax.plot([W0, W1], [0, 0], color=INK, lw=4)
ax.plot([W0, W1], [DEPTH, DEPTH], color=INK, lw=4)
ax.text(W0 + 6, 10, "Tile, 11 in deep (front of tank)", fontsize=11, color=INK)
ax.text(W0 + 6, DEPTH - 22, "Felt, 6 in deep, 1/4 in lower (back)", fontsize=11, color=INK)


def flip(pts):
    return [(y, x + X0) for x, y in pts]


def rect(x0, x1, y0, y1, **k):
    ax.add_patch(Polygon(flip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), **k))


rect(0, RUN, 0, LANE, fc=RAMP, ec=INK)
for x in RUNGS:
    rect(x, x + 5, 8, LANE, fc=RUNG, ec="none")
rect(RUN, FOOT, 0, LANE, fc=RAMP, ec=INK)
rect(0, FOOT, LANE, FOOT, fc=DECK, ec=INK)
cy, SKIN = LANE + 62, dict(fc="#c9a35c", ec=INK)
for x, s1 in ((72, 1), (72, -1), (150, 1), (150, -1)):
    ax.plot(*zip(*flip([(x, cy + s1 * 38), (x - 14, cy + s1 * 56)])), color="#8a6a30", lw=6,
            solid_capstyle="round", zorder=3)
t = np.linspace(0, 1, 60)
tx, ty, tw = 165 + 62 * np.sin(t * 2.6), cy - 4 - 160 * t ** 1.55, 15 * (1 - t) + 1.5
ax.add_patch(Polygon(flip(np.r_[np.c_[tx, ty + tw], np.c_[tx, ty - tw][::-1]]), zorder=4, **SKIN))
ax.add_patch(Ellipse(flip([(112, cy)])[0], 92, 135, zorder=5, **SKIN))
ax.add_patch(Polygon(flip([(55, cy - 26), (28, cy - 27), (4, cy), (28, cy + 27), (55, cy + 26)]), zorder=6, **SKIN))
ax.plot(*zip(*flip([(22, cy - 14), (22, cy + 14)])), "o", color=INK, ms=4, zorder=7)
ax.text(LANE / 2, X0 + 60, "Ramp\nup \u2191", fontsize=12, ha="center", va="center", zorder=8,
        bbox=dict(fc="white", ec="none", pad=2))
ax.annotate("Hide opens\nthis side", (FOOT + 4, X0 + 110), (FOOT + 90, X0 + 110), fontsize=11, ha="center",
            va="center", color=INK, arrowprops=dict(arrowstyle="->", color=INK, lw=1.5))
dim(ax, (0, X0 - 22), (LANE, X0 - 22), f"{LANE / IN:.1f} in")
dim(ax, (LANE, X0 - 22), (FOOT, X0 - 22), f"{(FOOT - LANE) / IN:.1f} in")
dim(ax, (-24, X0), (-24, X0 + FOOT), f"{FOOT / IN:.1f} in")
ax.set_xlim(W0, W1); ax.set_ylim(-8, DEPTH + 8)
for ax in axs[1]:
    ax.set_aspect("equal"); ax.axis("off")

out = Path(__file__).parent / "images" / "concept-sketch.png"
out.parent.mkdir(exist_ok=True)
fig.savefig(out, dpi=110, facecolor="white")
print(out)
