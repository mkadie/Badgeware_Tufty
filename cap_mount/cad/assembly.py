"""Assembly STEP files and the assembly illustration.

Head frame: X across the cap, Y forward (clip front face at Y=0), Z up, brim in the Z=0 plane.
Outputs:
  step/assembly.step                    - every part + hardware, badge as a plain envelope (public)
  step/assembly_with_tufty_model.step   - same, with the Tufty case model (needs the badge STEP; private)
  docs/assembly_exploded.png            - numbered exploded view + assembled view
Run: python3 assembly.py   (CadQuery 2.x, matplotlib, shapely)
"""
import os, sys
import numpy as np
import cadquery as cq
import cap_hud_mount as m
import cradle_v2 as c2
import accessories as acc
import stick_bay as sb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..")
TILT = 30.0
PUBLIC_ONLY = "--public" in sys.argv


def cyl_y(x, y0, z, r, h):      # cylinder along +Y
    return cq.Workplane("XZ", origin=(0, y0, 0)).center(x, z).circle(r).extrude(-h)


def cyl_x(x0, y, z, r, h):      # cylinder along +X
    return cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).circle(r).extrude(h)


def hex_x(x0, y, z, af, h):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).polygon(6, af / 0.866).extrude(h)


def badge_envelope(badge):
    """Plain stand-in for the badge: its outline extruded, plus the lanyard tab."""
    bb = badge.val().BoundingBox()
    sil = c2.silhouette(badge, bb.zmin + 0.05, 32.0, step=1.0).simplify(0.05)
    env = c2.wp_from_poly(sil, bb.zmin, 32.0)
    tab = m.box(-11, 11, 4.3, 5.9, 32.0, bb.zmax)
    return env.union(tab)


def parts(badge, real_badge):
    cradle, z_pin, y_pin, _ = c2.make_cradle(badge)
    P = {}
    P["brim_clip"] = (m.make_clip(), (0.95, 0.50, 0.10))
    P["arm"] = (m.make_arm(), (0.20, 0.55, 0.90))
    P["cradle"] = (c2.in_head(cradle, TILT), (0.30, 0.75, 0.30))
    bd = badge if real_badge else badge_envelope(badge)
    P["tufty_badge" if real_badge else "badge_envelope"] = (c2.in_head(bd, TILT), (0.55, 0.55, 0.60))
    # hardware
    mag = (0.80, 0.80, 0.85)
    for i, xm in enumerate((-m.mag_x, m.mag_x)):
        P["magnet_clip_%d" % (i + 1)] = (cyl_y(xm, -m.mag_t, m.z_mag, m.mag_d / 2, m.mag_t), mag)
        P["magnet_arm_%d" % (i + 1)] = (cyl_y(xm, 0.0, m.z_mag, m.mag_d / 2, m.mag_t), mag)
    steel = (0.25, 0.25, 0.28)
    xc = m.col_half_w
    # M3 x 30 socket screw: head in the left prong's counterbore, threads into the right prong (self-tap)
    xh = -xc + 2.5
    P["m3x30_screw"] = (cyl_x(xh - 3.0, m.y_ax, m.z_ax, 2.75, 3.0).union(cyl_x(xh, m.y_ax, m.z_ax, 1.5, 30.0)), steel)
    pin_c = (0.97, 0.97, 0.92)
    xb = c2.x_out + 2.6
    for i, s in enumerate((1, -1)):
        x0 = s * xb if s < 0 else xb - 15.0
        pin = cq.Workplane("YZ", origin=(x0, 0, 0)).center(y_pin, z_pin).circle(0.875).extrude(15.0)
        P["filament_pin_%d" % (i + 1)] = (c2.in_head(pin, TILT), pin_c)
    # Multi-Sensor Stick bay on the brim top (reference place for head tracking)
    at = lambda w: w.translate((0, -62.0, m.brim_t / 2))
    P["stick_bay"] = (at(sb.make_bay()), (0.95, 0.50, 0.10))
    P["stick_bay_cover"] = (at(sb.make_cover()), (0.30, 0.30, 0.32))
    P["multi_sensor_stick"] = (at(sb.board()), (0.10, 0.25, 0.60))
    # loose optional accessories beside the cap
    P["stick_sled"] = (acc.to_bed(acc.make_stick_sled()).translate((95, -60, m.brim_t / 2)), (0.95, 0.50, 0.10))
    P["pad_holder"] = (acc.to_bed(acc.make_pad_holder()).translate((115, 10, -60)), (0.95, 0.50, 0.10))
    # cap brim reference
    P["cap_brim_reference"] = (m.box(-75, 75, -115, -m.spine_t, -m.brim_t / 2, m.brim_t / 2), (0.85, 0.78, 0.62))
    return P


def save_step(P, path):
    asm = cq.Assembly(name="cap_hud_mount")
    for n, (w, col) in P.items():
        asm.add(w, name=n, color=cq.Color(*col))
    asm.save(path)


def tris(w, tol=0.15):
    vs, ts = w.val().tessellate(tol, 0.3)
    v = np.array([(p.x, p.y, p.z) for p in vs])
    return v[np.array(ts)] if len(ts) else np.zeros((0, 3, 3))


def rot_x(v, deg):
    t = np.radians(deg); x, y, z = v
    return np.array((x, y * np.cos(t) - z * np.sin(t), y * np.sin(t) + z * np.cos(t)))


SLIDE = rot_x((0, 0, -1), TILT)     # badge slides out of the cradle along its own -Z
EXPLODE = {   # part -> offset for the exploded view (main mount)
    "brim_clip": (0, -15, 0), "magnet_clip_1": (0, 0, 0), "magnet_clip_2": (0, 0, 0),
    "magnet_arm_1": (0, 12, 0), "magnet_arm_2": (0, 12, 0), "arm": (0, 28, 0),
    "m3x30_screw": (-45, 75, 0),
    "cradle": (0, 75, 0),
    "badge_envelope": tuple(np.array((0, 75, 0)) + 70 * SLIDE), "tufty_badge": tuple(np.array((0, 75, 0)) + 70 * SLIDE),
    "filament_pin_1": tuple(np.array((22, 75, 0)) + 18 * SLIDE), "filament_pin_2": tuple(np.array((-22, 75, 0)) + 18 * SLIDE),
}
MAIN = ["brim_clip", "magnet_clip_1", "magnet_clip_2", "magnet_arm_1", "magnet_arm_2", "arm",
        "m3x30_screw", "cradle", "badge_envelope", "tufty_badge", "filament_pin_1", "filament_pin_2"]
BAY = {"stick_bay": (0, 0, 0), "multi_sensor_stick": (0, 0, 14), "stick_bay_cover": (0, 0, 28)}
LABELS_MAIN = [(1, "brim_clip", "Brim clip"), (2, "magnet_clip_2", "4 x magnets 10x3"), (3, "arm", "Arm"),
               (4, "m3x30_screw", "M3x30 screw, threads into the arm"), (5, "cradle", "Cradle"),
               (6, "badge_envelope", "Tufty badge, slides up from below"), (7, "filament_pin_1", "2 x 15 mm filament pins")]
LABELS_BAY = [(8, "stick_bay", "Stick bay"), (9, "multi_sensor_stick", "Multi-Sensor Stick"), (10, "stick_bay_cover", "Press-fit cover")]


def draw(P, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    T = {n: tris(w) for n, (w, _) in P.items()}
    light = np.array([0.35, -0.55, 0.75]); light /= np.linalg.norm(light)

    def panel(ax, items, title, view, labels=(), zoom=1.3):
        allp = []
        for n, off in items:
            if n not in P:
                continue
            col = P[n][1]
            t = T[n] - P_SHIFT.get(n, 0) + np.array(off)
            nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9
            sh = 0.35 + 0.65 * np.clip(nrm @ light, 0, 1)
            a = 0.45 if n == "cap_brim_reference" else 1.0
            ax.add_collection3d(Poly3DCollection(t, facecolors=np.c_[sh * col[0], sh * col[1], sh * col[2], np.full(len(sh), a)], edgecolor="none"))
            allp.append(t.reshape(-1, 3))
            for num, pn, txt in labels:
                if pn == n or (pn == "badge_envelope" and n == "tufty_badge"):
                    cc = t.reshape(-1, 3); top = cc[cc[:, 2].argmax()]
                    ax.text(top[0], top[1], top[2] + 5, str(num), fontsize=14, weight="bold",
                            bbox=dict(boxstyle="circle", fc="white", ec="black"))
        a = np.concatenate(allp); mn, mx = a.min(0), a.max(0); cen = (mn + mx) / 2; r = (mx - mn).max() / 2
        ax.set_xlim(cen[0] - r, cen[0] + r); ax.set_ylim(cen[1] - r, cen[1] + r); ax.set_zlim(cen[2] - r, cen[2] + r)
        ax.set_box_aspect((1, 1, 1), zoom=zoom); ax.view_init(*view); ax.set_axis_off(); ax.set_title(title, fontsize=15)

    P_SHIFT.clear()
    fig = plt.figure(figsize=(20, 11))
    ax = fig.add_subplot(2, 3, (1, 5), projection="3d")
    panel(ax, [(n, EXPLODE.get(n, (0, 0, 0))) for n in MAIN], "Main mount, exploded (badge at 30 deg tilt)", (15, -40), LABELS_MAIN, 1.5)
    ax = fig.add_subplot(2, 3, 3, projection="3d")
    panel(ax, [(n, (0, 0, 0)) for n in MAIN if "pin" not in n] + [("stick_bay", (0, 0, 0)), ("stick_bay_cover", (0, 0, 0)),
          ("cap_brim_reference", (0, 0, 0))], "Assembled on the brim", (20, -55), (), 1.25)
    ax = fig.add_subplot(2, 3, 6, projection="3d")
    for n in BAY:   # show the bay on its own, at the origin
        bb = P[n][0].val().BoundingBox(); P_SHIFT[n] = np.array((0, -62.0, m.brim_t / 2))
    panel(ax, list(BAY.items()), "Optional Multi-Sensor Stick bay", (25, -60), LABELS_BAY, 1.2)
    key = "    ".join("%d  %s" % (n, t) for n, _, t in LABELS_MAIN + LABELS_BAY)
    fig.text(0.5, 0.02, key, ha="center", fontsize=12)
    plt.tight_layout(rect=(0, 0.04, 1, 1)); plt.savefig(path, dpi=85)


P_SHIFT = {}


def main():
    badge = c2.load_badge()
    P = parts(badge, real_badge=False)
    for a, b in (("cradle", "badge_envelope"), ("arm", "badge_envelope"), ("arm", "cradle"), ("brim_clip", "arm"),
                 ("stick_bay", "brim_clip"), ("stick_bay", "cap_brim_reference")):
        print("overlap %-10s %-16s %.3f mm3" % (a, b, m.inter(P[a][0], P[b][0])))
    if "--draw-only" not in sys.argv:
        save_step(P, os.path.join(OUT, "step", "assembly.step"))
    draw(P, os.path.join(OUT, "docs", "assembly_exploded.png"))
    if not PUBLIC_ONLY and "--draw-only" not in sys.argv:
        save_step(parts(badge, real_badge=True), os.path.join(OUT, "step", "assembly_with_tufty_model.step"))


if __name__ == "__main__":
    main()
