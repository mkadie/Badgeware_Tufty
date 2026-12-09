"""Boom assembly STEP files and illustration (default set-up: 350 mm eye-to-screen).

Outputs:
  step/boom_assembly.step                    every part + hardware + eye point and sight line, badge as an envelope (public)
  step/boom_assembly_with_tufty_model.step   same with the Tufty case model (needs the badge STEP; private)
  docs/boom_assembly.png                     side view with distances, exploded boom, counterweight
Run: python3 boom_assembly.py [--draw-only] [--public]
"""
import os, sys, math
import numpy as np
import cadquery as cq
import cap_hud_mount as m
import cradle_v2 as c2
import boom as b
import stick_bay as sb
from assembly import badge_envelope, tris, cyl_x, hex_x, save_step

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..")
PUBLIC_ONLY = "--public" in sys.argv
ORANGE, BLUE, GREEN, GREY, STEEL = (0.95, 0.5, 0.1), (0.2, 0.55, 0.9), (0.3, 0.75, 0.3), (0.55, 0.55, 0.6), (0.25, 0.25, 0.28)
WOOD = (0.85, 0.78, 0.62)


def config(D=b.target_d):
    pitch, uy, tilt, dd, ang = b.solve(D)
    return dict(pitch=pitch, uy=uy, tilt=tilt, D=dd, down=ang, rear=b.rear_min, joint=b.rear_min + b.stick_len)


def stick_local(r, L):
    return b.make_stick(L).translate((0, r, b.stick_w_root - b.stick_a / 2))


def screw_local(y, z_top, length=10.0):
    """M3 lock screw along local -Z with its head on top at z_top"""
    head = cq.Workplane("XY", origin=(0, 0, z_top)).center(0, y).circle(2.75).extrude(3.0)
    return head.union(cq.Workplane("XY", origin=(0, 0, z_top - length)).center(0, y).circle(1.5).extrude(length))


def bolt_x(y, z, x_head, length, head_left=True):
    return cyl_x(x_head - 3.0, y, z, 2.75, 3.0).union(cyl_x(x_head, y, z, 1.5, length))


def nut_x(x0, y, z):
    """M3 hex nut (5.5 mm across flats, 2.4 thick) on an X-axis bolt, from x0 towards +X"""
    return cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).polygon(6, 5.5 / 0.866).extrude(2.4)


def screw_hw(P):
    """4 x M3 x 14 socket screws + washers from the top, threading into the backing bosses' self-tap cavities"""
    for i, (xs, ys) in enumerate(b.screw_xy()):
        sc = (cq.Workplane("XY", origin=(0, 0, b.plate_t + 0.5)).center(xs, ys).circle(2.75).extrude(3.0)
              .union(cq.Workplane("XY", origin=(0, 0, b.plate_t + 0.5 - 14.0)).center(xs, ys).circle(1.5).extrude(14.0)))
        P["m3x14_screw_%d" % (i + 1)] = (sc, STEEL)
        P["m3_washer_%d" % (i + 1)] = (cq.Workplane("XY", origin=(0, 0, b.plate_t)).center(xs, ys).circle(3.5).circle(1.6).extrude(0.5), STEEL)


def parts(badge, real_badge, C, screws=False):
    P = {}
    p, uy, t = C["pitch"], C["uy"], C["tilt"]
    P["cap_brim_reference"] = (m.box(-80, 80, -72, 0, -m.brim_t, 0), WOOD)
    if screws:
        P["boom_base_screw"] = (b.make_base(screws=True), ORANGE)
        P["boom_backing_screw"] = (b.make_backing_screw(), ORANGE)
        screw_hw(P)
    else:
        P["boom_base"] = (b.make_base(), ORANGE)
        P["boom_backing"] = (b.make_backing(), ORANGE)
    P["boom_root"] = (b.boom_tf(b.make_root(), p), BLUE)
    P["boom_stick_220"] = (b.boom_tf(stick_local(C["rear"], b.stick_len), p), (0.9, 0.9, 0.88))
    P["boom_stick_150"] = (b.boom_tf(stick_local(C["joint"], b.ext_len), p), (0.9, 0.9, 0.88))
    P["boom_coupler"] = (b.boom_tf(b.make_coupler().translate((0, C["joint"], b.stick_w_root)), p), BLUE)
    P["boom_yoke"] = (b.yoke_place(b.make_yoke(), uy, p), BLUE)
    cradle, z_pin, y_pin, _ = c2.make_cradle(badge)
    P["cradle"] = (b.cradle_place(cradle, uy, p, t), GREEN)
    bd = badge if real_badge else badge_envelope(badge)
    P["tufty_badge" if real_badge else "badge_envelope"] = (b.cradle_place(bd, uy, p, t), GREY)
    # hardware
    # pitch and tilt screws: head in the left counterbore, through the self-tap hole in the right ear / prong,
    # with an M3 nut on the end (changed after the first assembly from M3 x 20 / x 30 with no nut)
    P["m3x30_pitch_screw"] = (bolt_x(b.yp, b.zp, -b.ear_out + b.cb_h, 30.0), STEEL)
    P["m3_nut_pitch"] = (nut_x(b.ear_out, b.yp, b.zp), STEEL)
    P["m3x35_hinge_screw"] = (b.yoke_place(bolt_x(0, 0, -b.col + b.cb_h, 35.0), uy, p), STEEL)
    P["m3_nut_hinge"] = (b.yoke_place(nut_x(b.col, 0, 0), uy, p), STEEL)
    w1r = b.sock_floor + 2 * b.wall + b.sock + 5.0
    P["m3x10_lock_root"] = (b.boom_tf(screw_local(0, w1r), p), STEEL)
    w1y = b.blk_bot + 2 * b.wall + b.sock + 5.0
    P["m3x10_lock_yoke"] = (b.yoke_place(screw_local(-14.0, w1y), uy, p), STEEL)
    hx = b.wall + b.sock / 2
    for i, yc in enumerate((-b.coupler_len / 4, b.coupler_len / 4)):
        s = screw_local(yc, hx + 5.0).translate((0, C["joint"], b.stick_w_root))
        P["m3x10_lock_coupler_%d" % (i + 1)] = (b.boom_tf(s, p), STEEL)
    pin_c = (0.97, 0.97, 0.92)
    xb = c2.x_out + 2.6
    for i, s in enumerate((1, -1)):
        x0 = s * xb if s < 0 else xb - 15.0
        pin = cq.Workplane("YZ", origin=(x0, 0, 0)).center(y_pin, z_pin).circle(0.875).extrude(15.0)
        P["filament_pin_%d" % (i + 1)] = (b.cradle_place(pin, uy, p, t), pin_c)
    # Multi-Sensor Stick bay on the badge's top strip, held by the badge's two screws (M3 x 14 through ear + badge)
    P["stick_bay"] = (b.cradle_place(sb.on_badge(sb.make_bay()), uy, p, t), ORANGE)
    P["stick_bay_cover"] = (b.cradle_place(sb.on_badge(sb.make_cover()), uy, p, t), (0.3, 0.3, 0.32))
    P["multi_sensor_stick"] = (b.cradle_place(sb.on_badge(sb.board()), uy, p, t), (0.10, 0.25, 0.60))
    for i, s in enumerate(sb.screws_on_badge()):
        P["badge_screw_m3x14_%d" % (i + 1)] = (b.cradle_place(s, uy, p, t), STEEL)
    # counterweight on the back strap (box floor against the strap, opening facing back)
    cw = lambda w: b.rot_x(w, 90).translate((0, -262.0, -55.0))
    P["counterweight_box"] = (cw(b.make_cw_box()), ORANGE)
    P["counterweight_lid"] = (cw(b.rot_x(b.make_cw_lid(), 180).translate((0, 0, 4.0 + b.cw_in[2] + 1.6))), (0.3, 0.3, 0.32))
    # eye point and line of sight (reference only)
    e = b.eye
    s = b.screen_point(uy, p, t)
    P["eye_point_reference"] = (cq.Workplane().add(cq.Solid.makeSphere(4.0, cq.Vector(*e))), (0.9, 0.2, 0.2))
    d = s - e
    P["line_of_sight_reference"] = (cq.Workplane().add(cq.Solid.makeCylinder(0.6, float(np.linalg.norm(d)), cq.Vector(*e), cq.Vector(*d))), (0.9, 0.2, 0.2))
    return P


def draw(P, C, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    T = {n: tris(w) for n, (w, _) in P.items()}
    fig = plt.figure(figsize=(18, 14))

    # ---- side view (from the wearer's right), orthographic Y-Z
    ax = fig.add_axes((0.01, 0.50, 0.98, 0.47))
    # schematic head
    th = np.linspace(0, 2 * np.pi, 200)
    hc = np.array([b.eye[1] - 80, b.eye[2] + 20])
    ax.fill(hc[0] + 95 * np.cos(th), hc[1] + 115 * np.sin(th), color=(0.93, 0.88, 0.82), zorder=0)
    skip = ("eye_point_reference", "line_of_sight_reference")
    order = sorted([n for n in P if n not in skip], key=lambda n: 0 if n == "cap_brim_reference" else 1)
    for n in order:
        t = T[n]
        if not len(t):
            continue
        col = P[n][1]
        ax.add_collection(PolyCollection(t[:, :, 1:3], facecolors=[col], edgecolors=[col], linewidths=0.1, zorder=2))
    e = b.eye; s = b.screen_point(C["uy"], C["pitch"], C["tilt"])
    ax.plot([e[1], s[1]], [e[2], s[2]], "--", color=(0.85, 0.1, 0.1), lw=1.5, zorder=3)
    ax.plot([e[1], e[1] + 380], [e[2], e[2]], ":", color="0.4", lw=1, zorder=3)
    ax.plot(e[1], e[2], "o", color=(0.85, 0.1, 0.1), ms=9, zorder=4)
    ax.text(e[1] - 8, e[2] - 18, "eye", ha="right", fontsize=13)
    mid = (e + s) / 2
    ax.text(mid[1], mid[2] - 22, "%.0f mm eye to screen\n%.0f deg below straight ahead" % (C["D"], C["down"]),
            ha="center", fontsize=14, color=(0.7, 0.05, 0.05))
    ax.text(-25, -20, "brim base, zip-tied or screwed", fontsize=12, ha="center")
    ax.text(b.yp + 25, b.zp - 22, "pitch screw (M3 x 30 + nut)", fontsize=12)
    ax.text(s[1] + 30, s[2] + 70, "yoke slides on the stick\n(lock screw) and holds\nthe cradle hinge (M3 x 35 + nut)", fontsize=12)
    ax.text(-262, -110, "counterweight\non back strap", fontsize=12, ha="center")
    ax.set_aspect("equal"); ax.set_xlim(-340, 400); ax.set_ylim(-150, 110); ax.axis("off")
    ax.set_title("Side view, default set-up (35 cm)", fontsize=16)

    # ---- exploded boom (3D)
    ax = fig.add_axes((0.0, 0.0, 0.55, 0.52), projection="3d")
    light = np.array([0.35, -0.55, 0.75]); light /= np.linalg.norm(light)
    items = {"boom_base": (0, 0, 0), "boom_backing": (0, 0, -35), "boom_root": (0, 0, 45), "m3x30_pitch_screw": (-30, 0, 45), "m3_nut_pitch": (30, 0, 45),
             "m3x10_lock_root": (0, 0, 75), "boom_stick_220": (0, 0, 90),
             "boom_coupler": (0, 0, 130), "m3x10_lock_coupler_1": (0, 0, 155), "m3x10_lock_coupler_2": (0, 0, 155),
             "boom_stick_150": (0, 0, 90), "boom_yoke": (0, 0, 45), "m3x10_lock_yoke": (0, 0, 75),
             "m3x35_hinge_screw": (-40, 0, 45), "m3_nut_hinge": (40, 0, 45), "cradle": (0, 0, 0),
             "badge_envelope": (0, 0, -70), "tufty_badge": (0, 0, -70)}
    labels = [(1, "boom_base", "Brim base"), (2, "boom_backing", "Backing plate"), (3, "boom_root", "Root"),
              (4, "boom_stick_220", "Stick 220"), (5, "boom_coupler", "Coupler"), (6, "boom_stick_150", "Stick 150"),
              (7, "boom_yoke", "Yoke"), (8, "cradle", "Cradle v2"), (9, "badge_envelope", "Tufty")]
    allp = []
    for n, off in items.items():
        if n not in P:
            continue
        col = P[n][1]
        t = T[n] + np.array(off)
        nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9
        sh = 0.35 + 0.65 * np.clip(nrm @ light, 0, 1)
        ax.add_collection3d(Poly3DCollection(t, facecolors=np.c_[sh * col[0], sh * col[1], sh * col[2]], edgecolor="none"))
        allp.append(t.reshape(-1, 3))
    for n, off in items.items():
        for num, pn, txt in labels:
            if n in P and (pn == n or (pn == "badge_envelope" and n == "tufty_badge")):
                cc = (T[n] + np.array(off)).reshape(-1, 3)
                if pn in ("boom_backing", "badge_envelope"):
                    p0 = cc[cc[:, 0].argmin()]; pos = (p0[0] - 25, p0[1], p0[2])
                else:
                    p0 = cc[cc[:, 2].argmax()]; pos = (p0[0], p0[1], p0[2] + 12)
                ax.text(*pos, str(num), fontsize=13, weight="bold", zorder=100,
                        bbox=dict(boxstyle="circle", fc="white", ec="black"))
    a = np.concatenate(allp); mn, mx = a.min(0), a.max(0); cen = (mn + mx) / 2; r = (mx - mn).max() / 2
    ax.set_xlim(cen[0] - r, cen[0] + r); ax.set_ylim(cen[1] - r, cen[1] + r); ax.set_zlim(cen[2] - r, cen[2] + r)
    ax.set_box_aspect((1, 1, 1), zoom=1.35); ax.view_init(14, -30); ax.set_axis_off()
    ax.text2D(0.05, 0.95, "Boom, exploded", transform=ax.transAxes, fontsize=16)

    ax = fig.add_axes((0.56, 0.04, 0.43, 0.44)); ax.axis("off")
    key = "\n".join("%d  %s" % (n, t) for n, _, t in labels)
    adj = ("Adjust:\n"
           "  pitch: loosen the M3 x 30 pitch screw's nut, set, tighten\n"
           "  distance: slide the yoke (or the stick in the root), tighten the lock screws\n"
           "  tilt: M3 x 35 hinge screw and nut\n"
           "  Every screw threads into a Chordasaurus self-tap hole;\n  the pitch and tilt screws also take an M3 nut\n\n"
           "Reach (12 deg below straight ahead):\n"
           "  220 + 150 stick: about 27 to 37 cm\n"
           "  220 + 220 stick: about 32 to 44 cm\n\n"
           "Counterweight box: 50 x 30 x 16 inside, holds about 100 g of\n"
           "steel nuts or 150 g of lead weights; 2 zip ties to the back strap")
    ax.text(0.0, 1.0, key, va="top", fontsize=13, family="monospace")
    ax.text(0.0, 0.62, adj, va="top", fontsize=13)
    plt.savefig(path, dpi=80)


def draw_screw_detail(P, path):
    """exploded stack of the screw-on brim attachment"""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    brim = m.box(-34, 34, -62, 0, -b.brim_t, 0)
    holes = None
    for xs, ys in b.screw_xy():
        h = cq.Workplane("XY", origin=(0, 0, -b.brim_t - 1)).center(xs, ys).circle(1.75).extrude(b.brim_t + 2)
        holes = h if holes is None else holes.union(h)
    items = [("brim, 4 holes drilled 3.5 mm", brim.cut(holes), WOOD, 0)]
    off = {"boom_base_screw": 30, "boom_backing_screw": -30}
    for n in ("boom_base_screw", "boom_backing_screw"):
        items.append((n, P[n][0], P[n][1], off[n]))
    for n in P:
        if n.startswith(("m3x14_screw", "m3_washer")):
            items.append((n, P[n][0], P[n][1], 55))
    light = np.array([0.35, -0.55, 0.75]); light /= np.linalg.norm(light)
    fig = plt.figure(figsize=(14, 10))
    ax = fig.add_axes((0, 0, 0.72, 1), projection="3d")
    allp = []
    for n, w, col, dz in items:
        t = tris(w) + np.array((0, 0, dz))
        nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9
        sh = 0.35 + 0.65 * np.clip(nrm @ light, 0, 1)
        ax.add_collection3d(Poly3DCollection(t, facecolors=np.c_[sh * col[0], sh * col[1], sh * col[2]], edgecolor="none"))
        allp.append(t.reshape(-1, 3))
    for num, fx, fy in ((1, 0.20, 0.82), (2, 0.19, 0.64), (3, 0.10, 0.44), (4, 0.18, 0.21)):
        ax.text2D(fx, fy, str(num), transform=ax.transAxes, fontsize=14, weight="bold",
                  bbox=dict(boxstyle="circle", fc="white", ec="black"))
    a = np.concatenate(allp); mn, mx = a.min(0), a.max(0); cen = (mn + mx) / 2; r = (mx - mn).max() / 2
    ax.set_xlim(cen[0] - r, cen[0] + r); ax.set_ylim(cen[1] - r, cen[1] + r); ax.set_zlim(cen[2] - r, cen[2] + r)
    ax.set_box_aspect((1, 1, 1), zoom=1.3); ax.view_init(18, -50); ax.set_axis_off()
    ax2 = fig.add_axes((0.66, 0.1, 0.33, 0.8)); ax2.axis("off")
    ax2.text(0, 1, "Screw-on brim attachment\n\n"
             "1  4 x M3 x 14 screws + washers\n"
             "2  boom_base_screw (top plate)\n"
             "3  cap brim: drill 4 x 3.5 mm,\n    using the top plate as a guide\n"
             "4  boom_backing_screw (under the brim):\n    4 blind self-tapping M3 holes,\n"
             "    the Chordasaurus case cavity.\n    The screws cut their own thread;\n    no nuts or inserts.\n\n"
             "M3 x 12 for a brim 1.5 to 4.5 mm,\nM3 x 14 for 3.5 to 6.5 mm.", va="top", fontsize=14)
    plt.savefig(path, dpi=80)


def main():
    badge = c2.load_badge()
    if "--screws" in sys.argv:
        C = config()
        P = parts(badge, real_badge=False, C=C, screws=True)
        for a in ("boom_base_screw", "boom_backing_screw"):
            for bn in ("cap_brim_reference", "boom_root"):
                print("overlap %s %s %.3f" % (a, bn, m.inter(P[a][0], P[bn][0])))
        hw = [n for n in P if n.startswith(("m3x14", "m3_washer"))]
        print("screw vs plates (only the backing threads, about 4 x 7 mm3 of rib):",
              ["%s/%s %.2f" % (h, pl, m.inter(P[h][0], P[pl][0])) for h in hw for pl in ("boom_base_screw", "boom_backing_screw")
               if m.inter(P[h][0], P[pl][0]) > 0.01])
        save_step(P, os.path.join(OUT, "step", "boom_assembly_screws.step"))
        draw_screw_detail(P, os.path.join(OUT, "docs", "boom_screw_attachment.png"))
        return
    C = config()
    print("config:", {k: round(v, 1) for k, v in C.items()})
    P = parts(badge, real_badge=False, C=C)
    names = [n for n in P if "reference" not in n]
    bad = []
    for i, a in enumerate(names):
        for bn in names[i + 1:]:
            v = m.inter(P[a][0], P[bn][0])
            if v > 0.01 and not (("bolt" in a or "bolt" in bn or "screw" in a or "screw" in bn or "lock" in a or "lock" in bn or "nylock" in a or "nylock" in bn
                                  or "pin" in a or "pin" in bn)) and {a, bn} != {"stick_bay_cover", "multi_sensor_stick"}:   # cover clamps the board edges
                bad.append((a, bn, v))
    print("part overlaps (hardware excluded):", bad or "none")
    if "--draw-only" not in sys.argv:
        save_step(P, os.path.join(OUT, "step", "boom_assembly.step"))
    draw(P, C, os.path.join(OUT, "docs", "boom_assembly.png"))
    if not PUBLIC_ONLY and "--draw-only" not in sys.argv:
        save_step(parts(badge, real_badge=True, C=C), os.path.join(OUT, "step", "boom_assembly_with_tufty_model.step"))


if __name__ == "__main__":
    main()
