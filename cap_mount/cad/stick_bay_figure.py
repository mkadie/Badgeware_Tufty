"""docs/stick_bay_exploded.png: the stick bay exploded, and the bay screwed onto the badge in the cradle.

The second panel needs Pimoroni's badge model (badge_case_solid_w_holes.step, kept out of git) for the
cradle; it is skipped when the model isn't there.
Run: python3 stick_bay_figure.py
"""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import stick_bay as sb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "stick_bay_exploded.png")
ORANGE, GREY, BLUE, GREEN, STEEL, BADGE = (0.95, 0.5, 0.1), (0.3, 0.3, 0.32), (0.1, 0.25, 0.6), (0.3, 0.75, 0.3), (0.25, 0.25, 0.28), (0.75, 0.75, 0.78)
LIGHT = np.array([-0.4, -0.6, 0.7]) / np.linalg.norm([-0.4, -0.6, 0.7])


def tris(w, tol=0.05):
    vs, ts = w.val().tessellate(tol, 0.2)
    v = np.array([(p.x, p.y, p.z) for p in vs])
    return v[np.array(ts)] if len(ts) else np.zeros((0, 3, 3))


def add(ax, w, color, shift=(0, 0, 0)):
    t = tris(w) + np.array(shift)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    k = 0.45 + 0.55 * np.clip(n @ LIGHT, 0, 1)
    fc = np.clip(np.outer(k, color), 0, 1)
    ax.add_collection3d(Poly3DCollection(t, facecolors=fc, edgecolors="none"))
    return t.reshape(-1, 3)


def finish(ax, pts, title, elev, azim):
    lo, hi = pts.min(0), pts.max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off()
    ax.set_title(title, fontsize=11)


def envelope(badge):
    """assembly.badge_envelope (a plain stand-in for Pimoroni's model) with the full-width tab and its corner holes"""
    import cadquery as cq
    import cap_hud_mount as m
    from assembly import badge_envelope
    tab = m.box(-40, 40, 4.3, 5.9, 32.0, 43.0)
    for sx in (-1, 1):
        tab = tab.cut(cq.Workplane("XZ").center(sx * sb.ear_x, sb.badge_hole_z).circle(1.5).extrude(-20, both=True))
    return badge_envelope(badge).union(tab)


def main():
    have_badge = os.path.exists(os.path.join(HERE, "badge_case_solid_w_holes.step"))
    fig = plt.figure(figsize=(12, 5.2) if have_badge else (6, 5.2), dpi=110)
    ax = fig.add_subplot(1, 2 if have_badge else 1, 1, projection="3d")
    pts = [add(ax, sb.make_bay(), ORANGE), add(ax, sb.board(), BLUE, (0, 0, 8)), add(ax, sb.make_cover(), GREY, (0, 0, 16))]
    finish(ax, np.vstack(pts), "Stick bay: ears 72 mm apart, like the badge's corner holes", 28, -60)
    if have_badge:
        import cradle_v2 as c2
        badge = c2.load_badge()
        cradle = c2.make_cradle(badge)[0]
        ax = fig.add_subplot(1, 2, 2, projection="3d")
        out = (0, -22, 0)                                  # bay pulled forward off the badge, screws further
        pts = [add(ax, cradle, GREEN), add(ax, envelope(badge), BADGE),
               add(ax, sb.on_badge(sb.make_bay()), ORANGE, out), add(ax, sb.on_badge(sb.make_cover()), GREY, out)]
        for s in sb.screws_on_badge():
            pts.append(add(ax, s, STEEL, (0, -40, 0)))
        finish(ax, np.vstack(pts), "On the badge: 2 x M3 x %.0f through ear + badge into the cradle" % sb.screw_len, 18, -62)
    fig.tight_layout()
    fig.savefig(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
