"""Assembly guides as PDF, with an exploded picture per step: single 220 mm stick (no coupler, no 150 stick).

Outputs:
  docs/assembly_guide_zip_ties.pdf   brim plates held by 2 zip ties
  docs/assembly_guide_screws.pdf     brim plates held by 4 x M3 screws through the brim
The badge is drawn as a plain envelope (no Pimoroni model in the pictures), but its outline comes from
badge_case_solid_w_holes.step, so that file must sit next to this script.
Run: python3 assembly_guide.py
"""
import os, textwrap
import numpy as np
import cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cap_hud_mount as m
import cradle_v2 as c2
import boom as b
import stick_bay as sb
import boom_assembly as ba
from assembly import rot_x as vrot_x
from stick_bay_figure import envelope

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
ORANGE, BLUE, GREEN, GREY, STEEL, WOOD = ba.ORANGE, ba.BLUE, ba.GREEN, (0.72, 0.72, 0.76), (0.3, 0.3, 0.33), ba.WOOD
WHITE, DARK, TIE, NAVY = (0.92, 0.92, 0.88), (0.3, 0.3, 0.32), (0.15, 0.15, 0.15), (0.10, 0.25, 0.60)
L1 = np.array([-0.35, -0.6, 0.72]); L1 /= np.linalg.norm(L1)
L2 = np.array([0.6, 0.3, 0.2]); L2 /= np.linalg.norm(L2)
_cache = {}


def tris(w, tol=0.08):
    k = id(w)
    if k not in _cache:
        vs, ts = w.val().tessellate(tol, 0.25)
        v = np.array([(p.x, p.y, p.z) for p in vs])
        _cache[k] = (w, v[np.array(ts)] if len(ts) else np.zeros((0, 3, 3)))
    return _cache[k][1]


# ---------------------------------------------------------------- set-up: one 220 stick, yoke at its front end
def single_stick_config():
    uy = b.rear_min + b.stick_len                       # 175: hinge at the stick's front end, longest reach
    best = None
    for p in np.arange(-10, 45, 0.25):
        d, a = b.view(uy, p, p - b.gaze_down)
        if best is None or abs(a - b.gaze_down) < best[0]:
            best = (abs(a - b.gaze_down), p, d, a)
    _, p, d, a = best
    return dict(pitch=float(p), uy=uy, tilt=float(p - b.gaze_down), D=float(d), down=float(a), rear=b.rear_min, joint=b.rear_min + b.stick_len)   # joint only places the unused coupler


def bvec(v, C):
    """a direction in the boom's own frame (Y along the stick, Z up off it) -> head frame"""
    return vrot_x(np.array(v, float), -C["pitch"])


def badge_frame_parts(badge):
    """cradle set-up drawn upright (tilt 0) in the badge frame: X right, Y back, Z up"""
    Q = {}
    cradle, z_pin, y_pin, _ = c2.make_cradle(badge)
    Q["cradle"] = cradle
    Q["badge"] = envelope(badge)
    to_badge = lambda w: w.translate((0, c2.yk, c2.zk))       # yoke-local -> badge frame
    Q["yoke"] = to_badge(b.make_yoke())
    stub = 70.0
    Q["stick"] = to_badge(b.make_stick(stub).translate((0, -stub + 2, b.stick_w_yoke - b.stick_a / 2)))
    Q["hinge_screw"] = to_badge(ba.bolt_x(0, 0, -b.col + b.cb_h, 35.0))
    Q["hinge_nut"] = to_badge(ba.nut_x(b.col, 0, 0))
    Q["lock_yoke"] = to_badge(ba.screw_local(-14.0, b.blk_bot + 2 * b.wall + b.sock + 5.0))
    xb = c2.x_out + 2.6
    for i, s in enumerate((1, -1)):
        x0 = s * xb if s < 0 else xb - 15.0
        Q["pin_%d" % (i + 1)] = cq.Workplane("YZ", origin=(x0, 0, 0)).center(y_pin, z_pin).circle(0.875).extrude(15.0)
    Q["bay"] = sb.on_badge(sb.make_bay())
    Q["cover"] = sb.on_badge(sb.make_cover())
    Q["board"] = sb.on_badge(sb.board())
    for i, s in enumerate(sb.screws_on_badge()):
        Q["bay_screw_%d" % (i + 1)] = s
    return Q


def brim_piece(hole_d):
    w = m.box(-48, 48, -72, 0, -b.brim_t, 0)
    for xs, ys in b.screw_xy():
        w = w.cut(cq.Workplane("XY", origin=(0, 0, -b.brim_t - 1)).center(xs, ys).circle(hole_d / 2).extrude(b.brim_t + 2))
    return w


def zip_ties():
    """one tie per side: down the front slot, under the backing, up the back slot, over the base"""
    out = []
    t, z_top, z_bot = 1.3, b.plate_t - 1.0, -b.brim_t - 2.0 + 1.0
    for xs in (-b.tie_x, b.tie_x):
        y0, y1 = b.tie_y[1] - t / 2, b.tie_y[0] + t / 2
        outer = m.box(xs - 2.3, xs + 2.3, y0, y1, z_bot - t, z_top + t)
        inner = m.box(xs - 3, xs + 3, y0 + t, y1 - t, z_bot, z_top)
        head = m.box(xs - 3.2, xs + 3.2, y0 - 2.0, y0 + 4.0, z_top, z_top + 3.5)
        tail = m.box(xs - 2.3, xs + 2.3, y0 - 30, y0 - 2.0, z_top + 1.0, z_top + 2.3)
        out.append(outer.cut(inner).union(head).union(tail))
    return out


# ---------------------------------------------------------------- drawing
def draw_scene(ax, items, elev, azim, zoom=1.0, labels=(), arrows=(), frame=None, title=None):
    """items: (workplane, colour, offset); labels: (number, xyz); arrows: (xyz_from, xyz_to) dashed travel lines"""
    allt, allc, pts = [], [], []
    for w, col, off in items:
        t = tris(w) + np.asarray(off, float)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        k = 0.38 + 0.5 * np.clip(n @ L1, 0, 1) + 0.18 * np.clip(n @ L2, 0, 1)
        allt.append(t); allc.append(np.clip(np.outer(k, col), 0, 1)); pts.append(t.reshape(-1, 3))
    pc = Poly3DCollection(np.concatenate(allt), facecolors=np.concatenate(allc), edgecolors="none", zorder=1)
    pc.set_rasterized(True)
    ax.computed_zorder = False
    ax.add_collection3d(pc)
    for a, c in arrows:
        a, c = np.asarray(a, float), np.asarray(c, float)
        ax.plot(*zip(a, c), ls=(0, (4, 3)), lw=1.0, color=(0.35, 0.35, 0.35), zorder=2)
    for num, p in labels:
        ax.text(*p, str(num), fontsize=11, weight="bold", ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec="black", lw=1.1))
    P = np.vstack(pts) if frame is None else np.asarray(frame, float)
    lo, hi = P.min(0), P.max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1), zoom=zoom); ax.view_init(elev, azim); ax.set_axis_off()
    if title:
        ax.set_title(title, fontsize=10, color=(0.3, 0.3, 0.3))


def top(w, off=(0, 0, 0), up=8.0, side=0.0):
    """label anchor: centre of the part's top, nudged up"""
    bb = w.val().BoundingBox()
    return np.array([(bb.xmin + bb.xmax) / 2 + side, (bb.ymin + bb.ymax) / 2, bb.zmax + up]) + np.asarray(off, float)


def centre(w, off=(0, 0, 0)):
    bb = w.val().BoundingBox()
    return np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2]) + np.asarray(off, float)


def wrap(lines, width):
    out = []
    for ln in lines:
        if not ln:
            out.append("")
            continue
        ind = len(ln) - len(ln.lstrip())
        out += textwrap.wrap(ln, width, subsequent_indent=" " * (ind + 3), initial_indent="")
    return "\n".join(out)


def page(pdf, heading, sub, draw, parts, steps, note=None, img_h=0.56, two=False, steps_title="Do this"):
    fig = plt.figure(figsize=(8.5, 11))
    fig.text(0.06, 0.955, heading, fontsize=19, weight="bold")
    if sub:
        fig.text(0.06, 0.93, sub, fontsize=10.5, color=(0.35, 0.35, 0.35))
    y_img = 0.92 - img_h
    if two:
        axs = [fig.add_axes((0.0, y_img, 0.56, img_h), projection="3d"), fig.add_axes((0.50, y_img, 0.50, img_h), projection="3d")]
    else:
        axs = [fig.add_axes((0.02, y_img, 0.96, img_h), projection="3d")]
    draw(*axs)
    y = y_img - 0.015
    if parts:
        fig.text(0.06, y, "Parts", fontsize=12.5, weight="bold")
        body = "\n".join("%2s  %s" % (n, t) for n, t in parts)
        fig.text(0.06, y - 0.022, body, fontsize=9.6, va="top", family="DejaVu Sans Mono", linespacing=1.45)
    fig.text(0.47 if parts else 0.06, y, steps_title, fontsize=12.5, weight="bold")
    fig.text(0.47 if parts else 0.06, y - 0.022, wrap(steps, 50 if parts else 100), fontsize=9.8, va="top", linespacing=1.4)
    if note:
        fig.text(0.06, 0.035, wrap([note], 118), fontsize=8.8, va="bottom", color=(0.4, 0.4, 0.4), style="italic")
    pdf.savefig(fig, dpi=170)
    plt.close(fig)


# ---------------------------------------------------------------- the guide
def build(variant, badge, Q, out):
    screws = variant == "screws"
    C = single_stick_config()
    P = {k: v[0] for k, v in ba.parts(badge, real_badge=False, C=C, screws=screws).items()}
    for k in ("boom_stick_150", "boom_coupler", "m3x10_lock_coupler_1", "m3x10_lock_coupler_2"):
        P.pop(k)
    base_k, back_k = ("boom_base_screw", "boom_backing_screw") if screws else ("boom_base", "boom_backing")
    brim = brim_piece(3.5 if screws else 2.0)
    base, back = P[base_k], P[back_k]
    head = [(P[k], c, (0, 0, 0)) for k, c in ((base_k, ORANGE), (back_k, ORANGE))] + [(brim, WOOD, (0, 0, 0))]
    ties = [] if screws else zip_ties()
    head_done = head + [(t, TIE, (0, 0, 0)) for t in ties] + [(P["m3x14_screw_%d" % i], STEEL, (0, 0, 0)) for i in range(1, 5) if screws] \
        + [(P["m3_washer_%d" % i], STEEL, (0, 0, 0)) for i in range(1, 5) if screws]
    label = "zip ties" if not screws else "4 M3 screws"
    sub = "Cap boom HUD mount for the Tufty 2350: one 220 mm stick, brim plates held by %s" % label
    hw = [("2", "M3 × 14 socket head: badge + stick bay into the cradle"),
          ("1", "M3 × 35 (or × 40): tilt hinge (cradle to yoke)"),
          ("1", "M3 × 30: pitch screw (root in the base's fork)"),
          ("2", "M3 nuts: on the ends of the pitch and tilt screws"),
          ("2", "M3 × 10: lock screws (root 1, yoke 1)"),
          ("2", "15 mm pieces of 1.75 mm filament: badge lock pins")]
    if screws:
        hw.insert(0, ("4", "M3 × 12 + 4 washers: brim plates (M3 × 14 for a brim over 4.5 mm)"))
        hw.append(("", "3.5 mm drill bit"))
    else:
        hw.insert(0, ("2", "zip ties up to 4.8 mm wide: brim plates"))
        hw.append(("", "an awl or a hot nail to pierce the brim"))
    prints = [("1", "%s.stl  (brim top plate)" % base_k), ("1", "%s.stl  (under the brim)" % back_k), ("1", "boom_root.stl"),
              ("1", "boom_stick_220.stl"), ("1", "boom_yoke.stl"), ("1", "cradle.stl"),
              ("1", "stick_bay.stl + stick_bay_cover.stl (optional)")]
    with PdfPages(out) as pdf:
        # ---- cover: finished, plus what to have
        boom_all = ["boom_root", "boom_stick_220", "boom_yoke", "cradle", "badge_envelope", "stick_bay", "stick_bay_cover",
                    "m3x30_pitch_screw", "m3_nut_pitch", "m3x35_hinge_screw", "m3_nut_hinge", "m3x10_lock_root", "m3x10_lock_yoke", "badge_screw_m3x14_1", "badge_screw_m3x14_2"]
        col = {"boom_root": BLUE, "boom_stick_220": WHITE, "boom_yoke": BLUE, "cradle": GREEN, "badge_envelope": GREY,
               "stick_bay": ORANGE, "stick_bay_cover": DARK}
        finished = head_done + [(P[k], col.get(k, STEEL), (0, 0, 0)) for k in boom_all]

        def d0(ax):
            draw_scene(ax, finished, 22, -128, zoom=1.7)
        page(pdf, "Cap boom: assembly guide", sub, d0, None,
             ["PRINT (every STL already lies in print orientation, no supports):"] + ["  %s × %s" % p for p in prints] +
             ["", "HARDWARE (M3 socket head; every hole is a self-tapping M3 cavity, the screw cuts its own thread on first insertion; only the pitch and tilt screws also take a nut):"] +
             ["  %s %s" % (q + " ×" if q else "  ", t) for q, t in hw] +
             ["", "This guide uses one 220 mm stick with the yoke at its front end: the screen sits about %.0f mm from the eye. "
              "For the designed 35 cm, add the coupler and the 150 stick between root and yoke (see cap_mount/docs/README.md)." % C["D"]],
             img_h=0.42, steps_title="What you need",
             note="Colours in the pictures: orange = brim plates and stick bay, blue = root and yoke, white = stick, green = cradle, "
                  "grey = the badge, dark = screws%s." % ("" if screws else " and zip ties"))

        # ---- step 1: brim plates
        if screws:
            items = [(brim, WOOD, (0, 0, 0)), (base, ORANGE, (0, 0, 32)), (back, ORANGE, (0, 0, -32))]
            for i in range(1, 5):
                items += [(P["m3_washer_%d" % i], STEEL, (0, 0, 55)), (P["m3x14_screw_%d" % i], STEEL, (0, 0, 75))]
            arrows = [((xs, ys, -40), (xs, ys, 90)) for xs, ys in b.screw_xy()]
            labels = [(1, top(base, (0, 0, 32), 6, -24)), (2, (52, -36, 0)), (3, top(back, (0, 0, -32), -14, -42)),
                      (4, top(P["m3_washer_1"], (0, 0, 55), 3, -10)), (5, top(P["m3x14_screw_1"], (0, 0, 75), 5, -10))]

            def d1(ax):
                draw_scene(ax, items, 20, -125, zoom=1.2, labels=labels, arrows=arrows)
            page(pdf, "1  Plates on the brim", sub, d1,
                 [(1, "boom_base_screw (fork up)"), (2, "cap brim: drill 4 × 3.5 mm"), (3, "boom_backing_screw"),
                  ("", "  (under the brim, bosses down)"), (4, "4 washers"), (5, "4 × M3 × 12")],
                 ["Put the top plate (1) on the brim with its front edge on the brim's front edge, centred left-right.",
                  "Drill the brim (2) through the plate's 4 holes with a 3.5 mm bit.",
                  "Hold the backing plate (3) under the brim, bosses down, holes lined up.",
                  "Drive the 4 screws (5) with washers (4) from the top into the backing's bosses. The first turn in cuts the thread.",
                  "Snug them in a cross pattern. Clamp the brim, don't crush it.",
                  "Brim over 4.5 mm thick: use M3 × 14."])
        else:
            items = [(brim, WOOD, (0, 0, 0)), (base, ORANGE, (0, 0, 32)), (back, ORANGE, (0, 0, -28))]
            arrows = [((xs, ys, -36), (xs, ys, 40)) for xs, ys in b.screw_xy()]
            labels = [(1, top(base, (0, 0, 32), 6, -24)), (2, (52, -36, 0)), (3, top(back, (0, 0, -28), -12, -42))]
            tied = head + [(t, TIE, (0, 0, 0)) for t in ties]

            def d1(ax1, ax2):
                draw_scene(ax1, items, 22, -125, zoom=1.15, labels=labels, arrows=arrows, title="exploded")
                draw_scene(ax2, tied, 28, -125, zoom=1.15, labels=[(4, top(ties[1], (0, 0, 0), 6, 2))], title="tied")
            page(pdf, "1  Plates on the brim", sub, d1,
                 [(1, "boom_base (fork up)"), (2, "cap brim: pierce 4 holes"), (3, "boom_backing"), (4, "2 zip ties")],
                 ["Put the base (1) on top of the brim with its front edge on the brim's front edge, centred left-right.",
                  "Push an awl through the brim (2) at each of the base's 4 slots.",
                  "Hold the backing plate (3) under the brim with its slots under the holes.",
                  "On each side run one zip tie (4) down through the front slot, along under the backing, up through the back slot, and lock it on top.",
                  "Pull both ties tight and trim the tails."], two=True)

        # ---- step 2: root, stick, pitch screw
        up, fwd, left = bvec((0, 0, 30), C), bvec((0, 70, 0), C), np.array([-45.0, 0, 0])
        root, stick, pitch, lock_r = P["boom_root"], P["boom_stick_220"], P["m3x30_pitch_screw"], P["m3x10_lock_root"]
        nut_p = P["m3_nut_pitch"]
        right = -left
        items = head_done + [(root, BLUE, up), (stick, WHITE, up + fwd), (pitch, STEEL, left), (lock_r, STEEL, up + bvec((0, 0, 28), C)), (nut_p, STEEL, right)]
        piv = np.array([0.0, b.yp, b.zp])
        arrows = [(piv + (-60, 0, 0), piv + (12, 0, 0)), (centre(root, up) + bvec((0, -50, 0), C), centre(root, up) + bvec((0, 30, 0), C)),
                  (centre(lock_r), centre(lock_r, up + bvec((0, 0, 28), C)) + bvec((0, 0, 8), C))]
        labels = [(1, top(root, up, 4, -16)), (2, centre(stick, up + fwd) + bvec((0, 70, 9), C)), (3, piv + (-75, 0, 0)),
                  (4, top(lock_r, up + bvec((0, 0, 28), C), 6, 0)), (5, centre(nut_p, right) + (14, 0, 6))]
        arrows.append((centre(nut_p, right) + (10, 0, 0), piv + (b.ear_out + 3, 0, 0)))

        def d2(ax):
            draw_scene(ax, items, 16, -128, zoom=1.75, labels=labels, arrows=arrows)
        page(pdf, "2  Root and stick", sub, d2,
             [(1, "boom_root"), (2, "boom_stick_220"), (3, "M3 × 30 (pitch screw)"), (4, "M3 × 10 (root lock)"), (5, "M3 nut")],
             ["Push the stick (2) through the root's square socket (1) until its back end sticks out about 45 mm behind the root.",
              "Set the root's tongue down into the base's fork.",
              "Drive the M3 × 30 (3) in from the left side through the counterbored ear, the root and the right ear, until its end comes out of the right ear.",
              "Screw the nut (5) onto the end. Tighten it just enough to hold the boom's angle; you set the angle on your head in step 6.",
              "Drive the lock screw (4) down into the root's boss until it presses on the stick."])

        # ---- step 3: yoke
        yoke, lock_y = P["boom_yoke"], P["m3x10_lock_yoke"]
        fy = bvec((0, 55, 0), C)
        items = head_done + [(root, BLUE, (0, 0, 0)), (stick, WHITE, (0, 0, 0)), (pitch, STEEL, (0, 0, 0)), (nut_p, STEEL, (0, 0, 0)), (lock_r, STEEL, (0, 0, 0)),
                             (yoke, BLUE, fy), (lock_y, STEEL, fy + bvec((0, 0, 28), C))]
        arrows = [(centre(yoke) + bvec((0, -40, 8), C), centre(yoke, fy) + bvec((0, 10, 8), C)),
                  (centre(lock_y, fy), centre(lock_y, fy + bvec((0, 0, 36), C)))]
        labels = [(1, top(yoke, fy, 5, 18)), (2, top(lock_y, fy + bvec((0, 0, 28), C), 6, 0))]
        frame = np.vstack([tris(w).reshape(-1, 3) + o for w, _, o in items[-4:]])

        def d3(ax):
            draw_scene(ax, items, 18, -120, zoom=1.55, labels=labels, arrows=arrows, frame=np.vstack([frame, centre(root)]))
        page(pdf, "3  Yoke on the stick's front end", sub, d3,
             [(1, "boom_yoke (hinge prongs down)"), (2, "M3 × 10 (yoke lock)")],
             ["Slide the yoke (1) onto the front end of the stick, hinge prongs hanging down, until the stick end is flush with the yoke's front face.",
              "Drive the lock screw (2) down into the yoke's boss, just snug for now. You slide the yoke back to set the reading distance in step 6.",
              "With one 220 stick the yoke at the very front gives the longest reach, about %.0f mm eye to screen." % C["D"]])

        # ---- step 4: cradle, badge, pins (badge frame, cradle upright)
        yk_up = np.array([0, 0, 28.0])
        ctx = [(Q["yoke"], BLUE, yk_up), (Q["stick"], WHITE, yk_up), (Q["lock_yoke"], STEEL, yk_up)]
        ctx_done = ctx + [(Q["hinge_screw"], STEEL, yk_up), (Q["hinge_nut"], STEEL, yk_up)]
        items = ctx + [(Q["cradle"], GREEN, (0, 0, 0)), (Q["hinge_screw"], STEEL, yk_up + (-60, 0, 0)), (Q["hinge_nut"], STEEL, yk_up + (45, 0, 0)),
                       (Q["badge"], GREY, (0, 0, -75)), (Q["pin_1"], WHITE, (30, 0, 0)), (Q["pin_2"], WHITE, (-30, 0, 0))]
        hz = np.array([0, c2.yk, c2.zk])
        arrows = [(hz + yk_up + (-80, 0, 0), hz + (22, 0, 0)), (centre(Q["badge"], (0, 0, -40)), centre(Q["badge"], (0, 0, -8))),
                  (centre(Q["pin_1"], (40, 0, 0)), centre(Q["pin_1"])), (centre(Q["pin_2"], (-40, 0, 0)), centre(Q["pin_2"]))]
        labels = [(1, top(Q["cradle"], (0, 0, 0), -18, 62)), (2, hz + yk_up + (-96, 0, 0)), (3, top(Q["badge"], (0, 0, -75), -55, 58)),
                  (4, centre(Q["pin_1"], (44, 0, 10))), (5, centre(Q["hinge_nut"], yk_up + (45, 0, 0)) + (10, 0, 8))]
        arrows.append((centre(Q["hinge_nut"], yk_up + (60, 0, 0)), hz + yk_up + (b.col + 3, 0, 0)))

        def d4(ax):
            draw_scene(ax, items, 16, -62, zoom=1.25, labels=labels, arrows=arrows)
        page(pdf, "4  Cradle on the yoke, badge in the cradle", sub, d4,
             [(1, "cradle"), (2, "M3 × 35 or × 40 (tilt hinge)"), (3, "Tufty badge (screen facing you)"), (4, "2 × 15 mm of 1.75 mm filament"), (5, "M3 nut")],
             ["Put the cradle's knuckle (1) between the yoke's two hinge prongs.",
              "Drive the M3 × 35 (2) in from the left through the counterbored prong, the knuckle and the right prong, until its end comes out of the right prong.",
              "Screw the nut (5) onto the end. Snug: it holds the tilt by friction.",
              "Slide the badge (3) up into the cradle from below, screen facing forward, until its top sits against the cradle's top blocks. A USB-C cable fits through the window in the cradle's left rail.",
              "Push one filament pin (4) into the hole in each side of the cradle's lower edge to lock the badge in.",
              "Picture: drawn upright; on the cap the cradle hangs from the yoke at the tilt you set."])

        # ---- step 5: stick bay
        base5 = [(Q["cradle"], GREEN, (0, 0, 0)), (Q["badge"], GREY, (0, 0, 0)), (Q["pin_1"], WHITE, (0, 0, 0)), (Q["pin_2"], WHITE, (0, 0, 0))] + \
            [(w, c, (0, 0, 0)) for w, c, _ in ctx_done]
        o_bay, o_brd, o_cov, o_scr = (0, -28, 0), (0, -46, 0), (0, -62, 0), (0, -92, 0)
        items = base5 + [(Q["bay"], ORANGE, o_bay), (Q["board"], NAVY, o_brd), (Q["cover"], DARK, o_cov),
                         (Q["bay_screw_1"], STEEL, o_scr), (Q["bay_screw_2"], STEEL, o_scr)]
        hole = [np.array([sx * sb.ear_x, sb.badge_tab_y, sb.badge_hole_z]) for sx in (-1, 1)]
        arrows = [(h + (0, -100, 0), h + (0, 12, 0)) for h in hole]
        labels = [(1, centre(Q["board"], o_brd) + (0, 0, 9)), (2, centre(Q["bay"], o_bay) + (-30, 0, 10)), (3, centre(Q["cover"], o_cov) + (22, 0, 9)),
                  (4, hole[1] + (0, -110, 8))]
        foc = np.vstack([tris(w).reshape(-1, 3) + o for w, _, o in items[-5:]] + [tris(Q["cradle"]).reshape(-1, 3)])

        def d5(ax):
            draw_scene(ax, items, 22, -58, zoom=1.2, labels=labels, arrows=arrows, frame=foc)
        page(pdf, "5  Stick bay on the badge (optional)", sub, d5,
             [(1, "Multi-Sensor Stick"), (2, "stick_bay"), (3, "stick_bay_cover"), (4, "2 × M3 × 14")],
             ["Lay the Multi-Sensor Stick (1) in the bay (2), components up, with its Qw/ST sockets at the bay's two end windows.",
              "Press the cover (3) on. It clamps the board's long edges.",
              "Lay the bay on the badge's top strip, cover facing you, with its two end ears over the badge's top corner holes.",
              "Drive the two M3 × 14 (4) through ear and badge into the cradle's self-tap holes. Stop when the ears are snug.",
              "Plug the Qw/ST cable into either end.",
              "Without the bay: screw the badge's two corner holes to the cradle with 2 × M3 × 12 instead."])

        # ---- step 6: on the head, adjust
        eye = b.eye
        s = b.screen_point(C["uy"], C["pitch"], C["tilt"])
        sight = cq.Workplane().add(cq.Solid.makeCylinder(0.8, float(np.linalg.norm(s - eye)), cq.Vector(*eye), cq.Vector(*(s - eye))))
        eyeball = cq.Workplane().add(cq.Solid.makeSphere(5.0, cq.Vector(*eye)))
        cap = m.box(-80, 80, -72, 0, -b.brim_t, 0)
        items6 = [(w, c, o) for w, c, o in finished if w is not brim] + [(cap, WOOD, (0, 0, 0)), (sight, (0.85, 0.2, 0.2), (0, 0, 0)),
                                                                        (eyeball, (0.85, 0.2, 0.2), (0, 0, 0))]

        def d6(ax):
            draw_scene(ax, items6, 8, -158, zoom=1.6, labels=[(1, piv + (-30, 0, 12)), (2, centre(yoke) + (-30, 0, 18)),
                                                             (3, hz * 0 + centre(P["m3x35_hinge_screw"]) + (-30, 0, -8))])
        page(pdf, "6  Put it on and adjust", sub, d6,
             [(1, "pitch: M3 × 30 + nut"), (2, "distance: yoke lock"), (3, "tilt: M3 × 35 + nut")],
             ["Put the cap on. The red line is your line of sight in the picture: about %.0f° below straight ahead." % b.gaze_down,
              "Distance: loosen the yoke lock (2), slide the yoke back until the screen is sharp and comfortable, tighten.",
              "Pitch: loosen the pitch screw's nut (1), lower the boom until the screen sits just below your straight-ahead view, tighten.",
              "Tilt: loosen the hinge nut (3) a little, turn the cradle until the screen faces your eyes square on, snug the nut.",
              "Trim any stick that sticks out past the yoke if it bothers you.",
              "Heavy on the front? An optional counterweight box (counterweight_box + lid, about 100 g of nuts) zip-ties to the back strap."],
             note="Set-up drawn: pitch %.1f°, screen %.0f mm from the eye, %.0f° below straight ahead (one 220 stick, yoke at the front end)."
                  % (C["pitch"], C["D"], C["down"]))
        d = pdf.infodict()
        d["Title"] = "Cap boom assembly guide (%s)" % label
        d["Subject"] = "Tufty 2350 cap boom HUD mount, single 220 mm stick"
    print("wrote", out, "set-up", {k: round(v, 1) for k, v in C.items() })


def main():
    badge = c2.load_badge()
    Q = badge_frame_parts(badge)
    build("zip", badge, Q, os.path.join(DOCS, "assembly_guide_zip_ties.pdf"))
    build("screws", badge, Q, os.path.join(DOCS, "assembly_guide_screws.pdf"))


if __name__ == "__main__":
    main()
