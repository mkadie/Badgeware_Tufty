"""Cap boom: puts the Tufty out at a comfortable reading distance in front of the eyes.

Why a boom: the first mount held the screen about 10 cm from the eye, closer than most adults
can focus. Phone users hold text about 37 cm away (Boccardo 2020, n=233, 36.8 +/- 6.6 cm;
non-presbyopes 35 +/- 6.4 cm, presbyopes 39 +/- 6.1 cm). The boom is set up for 35 cm and
adjusts from about 25 cm to about 45 cm, which covers roughly 90% of that study's readers.
People over about 50 need their usual reading correction at any of these distances.

Head frame (mm): X = wearer's right, Y = forward, Z = up. The brim's top face is Z = 0, its
front edge is Y = 0. Assumed eye (MEASURE on yourself): 85 mm behind the brim edge, 35 mm below
the brim's top face.

Parts (all print without supports, flat face on the bed, STLs in print orientation):
  boom_base        plate on top of the brim with the pitch fork; 2 zip ties through 4 awl holes
  boom_backing     thin plate under the brim; the zip ties clamp the brim between the two plates
  boom_base_screw + boom_backing_screw  screw-on option: 4 M3 through the brim into self-tap bosses
  boom_root        sits in the fork on an M3 friction bolt (boom pitch); square through-socket
  boom_stick_220   10 x 10 mm square, 220 mm, through the root
  boom_stick_150   front extension (or a second 220 for longer reach), joined by boom_coupler
                   (or use one 10 mm square aluminium tube cut to length: about 12x stiffer)
  boom_yoke        slides along the stick, carries the cradle v2 hinge (M3 x 35 + nut, screen tilt)
  counterweight    box for nuts / fishing weights, zip-tied to the cap's back strap; press-fit lid

Adjustments, all with screws:
  pitch     M3 x 30 through the fork and the right ear's self-tap hole, M3 nut on the end: loosen, set, tighten
  distance  yoke slides along the stick; M3 x 10 lock screw on top. Stick also slides in the root.
  tilt      cradle hinge, M3 x 35 (or x 40) through the right prong, M3 nut on the end
Every screw hole is the Chordasaurus M3 self-tap cavity (selftap.py), no inserts. After the first
assembly the pitch and tilt screws went up to M3 x 30 / x 35 with an M3 nut on the end.

Run: python3 boom.py   (CadQuery 2.x).  Needs badge_case_solid_w_holes.step for the fit checks.
"""
import os, sys, math
import numpy as np
import cadquery as cq
import cap_hud_mount as m
import cradle_v2 as c2
import selftap as st
from selftap import self_tap, self_tap_x, counterbore_x

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..")

# ---------------------------------------------------------------- parameters
jc = m.joint_clear             # 0.15 total
stick_a = 10.0                 # stick section (square)
stick_len = 220.0              # rear stick segment (fits a 250 mm bed, or diagonally on 180 x 180)
ext_len = 150.0                # front extension segment (print a second 220 for longer distances)
coupler_len = 50.0
rear_min = -45.0               # stick's rear end no further back than this (along the stick) or it hits the crown
sock = stick_a + jc            # 10.15 socket
wall = 2.4
# M3 self-tapping holes: T-Rex's thread-cutter cavity from the Chordasaurus case (M3ThreadCutter.step, the same
# file as chord_braille mech/case): a 3.2 bore with three 0.75 lobes leaving ribs at 2.6 for the screw to cut,
# 1.5 lead-in where the screw enters. No nuts, no inserts, no pilot drilling.
self_tap_len = st.SELF_TAP_LEN # 7.3 blind cavity depth, as in the Chordasaurus panel bosses (7.0 of thread)
cb_d, cb_h = 6.4, 2.5          # counterbore for the hinge screw heads (Chordasaurus uses 6.4)
bolt_d = m.bolt_hole           # 3.3
tie_w, tie_t = 5.5, 2.2        # zip tie slots (ties up to 4.8 x 1.3)

# eye model (MEASURE): brim top Z=0, brim edge Y=0
eye = np.array([0.0, -85.0, -35.0])
gaze_down = 12.0               # screen centre this far below straight ahead (deg)
target_d = 350.0               # designed eye-to-screen distance
brim_t = m.brim_t

# base / pivot
plate_t = 3.0
base_x = 28.0                  # half width
base_y0, base_y1 = -58.0, 0.0
yp, zp = -16.0, 12.0           # pivot axis (head frame)
ear_in = 6.0 + jc / 2          # 6.075: fork gap 12.15 for a 12.0 tongue
ear_out = 11.5
ear_apex = 6.5                 # apex of the ear tent above the pivot
tie_x = 21.0
tie_y = (-8.0, -50.0)

# root (boom-local: Y = along the stick, Z = up from the stick, pivot at origin)
root_half = 15.0               # socket length 30
sock_floor = 8.0               # socket block starts this far above the pivot
stick_w_root = sock_floor + wall + sock / 2      # stick axis above the pivot: 15.475

# yoke (boom-local, hinge at origin)
y_blk0 = -25.0                 # yoke bed face
blk_bot = 6.5                  # block bottom above the hinge (clears the 5.5 knuckle)
stick_w_yoke = blk_bot + wall + sock / 2         # 13.975
k = m.knuckle_r
slot_half = m.slot_half        # 10.2
col = m.col_half_w             # 16.4

# screen centre in the badge frame (front face, a little above the middle of the bezel)
screen_b = np.array([0.0, 0.0, 2.0])


# ---------------------------------------------------------------- helpers
def poly_xz(pts, y0, y1):
    """polygon in (X,Z) extruded along Y from y0 to y1"""
    return cq.Workplane("XZ", origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1 - y0))


def hole_x(y, z, d, x0, x1, up=(1, 0)):
    """round hole along X with a 45 deg teardrop point toward direction `up` in (Y,Z)"""
    r = d / 2
    h = cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).circle(r).extrude(x1 - x0)
    uy, uz = up
    py, pz = -uz, uy
    tri = [(y + r * 0.7071 * (py + uy) / 1, z + r * 0.7071 * (pz + uz)),
           (y + r * 1.4142 * uy, z + r * 1.4142 * uz),
           (y + r * 0.7071 * (-py + uy), z + r * 0.7071 * (-pz + uz))]
    return h.union(m.poly_yz(tri, x0, x1))


def hole_z(x, y, d, z0, z1, up=(0, 1)):
    """round hole along Z with a teardrop point toward `up` in (X,Y)"""
    r = d / 2
    h = cq.Workplane("XY", origin=(0, 0, z0)).center(x, y).circle(r).extrude(z1 - z0)
    ux, uy = up
    px, py = -uy, ux
    tri = [(x + r * 0.7071 * (px + ux), y + r * 0.7071 * (py + uy)),
           (x + r * 1.4142 * ux, y + r * 1.4142 * uy),
           (x + r * 0.7071 * (-px + ux), y + r * 0.7071 * (-py + uy))]
    return h.union(m.poly_xy(tri, z0, z1))


def rot_x(w, deg, about=(0, 0, 0)):
    a = cq.Vector(*about)
    return w.rotate(a, a + cq.Vector(1, 0, 0), deg)


# ---------------------------------------------------------------- base + backing
def plan_outline(c=6.0):
    x, y0, y1 = base_x, base_y0, base_y1
    return [(-x + c, y0), (x - c, y0), (x, y0 + c), (x, y1), (-x, y1), (-x, y0 + c)]


def tie_slots(z0, z1):
    s = None
    for xs in (-tie_x, tie_x):
        for ys in tie_y:
            b = m.box(xs - tie_w / 2, xs + tie_w / 2, ys - tie_t / 2, ys + tie_t / 2, z0, z1)
            s = b if s is None else s.union(b)
    return s


def make_base(screws=False):
    """screws=False: zip-tie version. screws=True: 4 M3 clearance holes to bolt through the brim."""
    plate = m.poly_xy(plan_outline(), 0, plate_t)
    if screws:
        for xs, ys in screw_xy():
            plate = plate.cut(m.poly_xy([(xs + cx, ys + cy) for cx, cy in circ(m3_clear / 2)], -1, plate_t + 1))
    else:
        # tie grooves on top so the ties sit flush (1 mm)
        for xs in (-tie_x, tie_x):
            plate = plate.cut(m.box(xs - tie_w / 2 - 0.1, xs + tie_w / 2 + 0.1, tie_y[1], tie_y[0], plate_t - 1.0, plate_t + 1))
        plate = plate.cut(tie_slots(-1, plate_t + 1))
    # fork ears: 45 deg tents rising from the plate, apex above the pivot
    hgt = zp + ear_apex - plate_t
    tent = [(yp - hgt, plate_t - 0.01), (yp + hgt, plate_t - 0.01), (yp, zp + ear_apex)]
    for s in (-1, 1):
        x0, x1 = sorted((s * ear_in, s * ear_out))
        plate = plate.union(m.poly_yz(tent, x0, x1))
    # pitch screw: counterbored clearance hole in the left ear, self-tap cavity in the right ear
    plate = plate.cut(hole_x(yp, zp, bolt_d, -ear_out - 1, ear_in + 0.5, up=(0, 1)))
    plate = plate.cut(counterbore_x(yp, zp, -ear_out, cb_h, cb_d, up=(0, 1)))
    plate = plate.cut(self_tap_x(yp, zp, ear_in - 0.01, ear_out + 0.01, up=(0, 1)))
    # 0.4 x 45 elephant-foot chamfer around the bed edge
    return plate


def make_backing():
    t = 2.0
    p = m.poly_xy(plan_outline(), -brim_t - t, -brim_t)
    for xs in (-tie_x, tie_x):
        p = p.cut(m.box(xs - tie_w / 2 - 0.1, xs + tie_w / 2 + 0.1, tie_y[1], tie_y[0], -brim_t - t - 1, -brim_t - t + 1.0))
    return p.cut(tie_slots(-brim_t - t - 1, 1))


# ---------------------------------------------------------------- screw-on version
m3_clear = 3.4                 # vertical M3 clearance hole in the top plate (prints slightly undersize)
boss_a = 10.0                  # boss square under the backing plate
back_t = 2.0
boss_h = self_tap_len + 1.2 - back_t   # 6.5: 7.3 self-tap cavity + 1.2 closed floor, so no screw tip shows


def screw_xy():
    return [(xs, ys) for xs in (-tie_x, tie_x) for ys in tie_y]


def circ(r, n=48):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def make_backing_screw():
    """backing plate with 4 bosses underneath, each with a blind M3 self-tap cavity entering from the brim side.
    Head frame: plate under the brim, bosses hanging below it. Prints brim face down (bosses up)."""
    z_top = -brim_t
    z_pl = z_top - back_t
    z_bot = z_pl - boss_h
    p = m.poly_xy(plan_outline(), z_pl, z_top)
    c = 2.0
    a = boss_a / 2
    sq = [(-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c)]
    for xs, ys in screw_xy():
        p = p.union(m.poly_xy([(xs + u, ys + v) for u, v in sq], z_bot, z_pl + 0.01))
    for xs, ys in screw_xy():
        p = p.cut(self_tap(xs, ys, z_top + 0.01, z_top - self_tap_len))
    return p


# ---------------------------------------------------------------- root (boom-local, pivot at origin)
def make_root():
    w0, w1 = sock_floor, sock_floor + 2 * wall + sock
    hx = wall + sock / 2                                   # 7.475
    blk = m.box(-hx, hx, -root_half, root_half, w0, w1)
    # tongue: 45 deg triangle down to the pivot, 12.0 wide
    tw = ear_in - jc / 2                                   # 6.0
    tongue = m.poly_yz([(-root_half, w0 + 0.01), (root_half, w0 + 0.01), (0, w0 - root_half)], -tw, tw)
    r = blk.union(tongue)
    # lock-screw boss on top, 45 deg underside toward -Y (print down)
    bz = 5.0
    r = r.union(m.poly_yz([(-4 - bz, w1 - 0.01), (4, w1 - 0.01), (4, w1 + bz), (-4, w1 + bz)], -4.5, 4.5))
    # stick socket (through, along Y)
    sw = stick_w_root
    r = r.cut(m.box(-sock / 2, sock / 2, -root_half - 1, root_half + 1, sw - sock / 2, sw + sock / 2))
    # pivot hole along X, teardrop toward +Y (print up)
    r = r.cut(hole_x(0, 0, bolt_d, -tw - 1, tw + 1, up=(1, 0)))
    # lock screw along Z, teardrop toward +Y
    r = r.cut(self_tap(0, 0, w1 + bz, sw, up=(0, 1)))
    return r


# ---------------------------------------------------------------- yoke (boom-local, hinge at origin)
def make_yoke():
    hx = wall + sock / 2
    w1 = blk_bot + 2 * wall + sock
    blk = m.box(-hx, hx, y_blk0, 0, blk_bot, w1)
    web = m.box(-col, col, y_blk0, 0, blk_bot, blk_bot + wall)
    # hanger prongs: the old arm column shape (point in front of the hinge)
    e = blk_bot + 0.01
    hang = m.poly_yz([(y_blk0, -k), (0, -k), (k, 0), (k - e, e), (y_blk0, e)], -col, col)
    y = blk.union(web).union(hang)
    # knuckle slot
    y = y.cut(m.box(-slot_half, slot_half, -13.0, k + 2, -k - 1, blk_bot))
    # stick socket (through)
    sw = stick_w_yoke
    y = y.cut(m.box(-sock / 2, sock / 2, y_blk0 - 1, 1, sw - sock / 2, sw + sock / 2))
    # hinge bolt hole, teardrop toward +Y (print up)
    # tilt screw: counterbored clearance hole in the left prong, self-tap cavity in the right prong
    y = y.cut(hole_x(0, 0, bolt_d, -col - 1, slot_half + 0.5, up=(1, 0)))
    y = y.cut(counterbore_x(0, 0, -col, cb_h, cb_d, up=(1, 0)))
    y = y.cut(self_tap_x(0, 0, slot_half - 0.01, col + 0.01, up=(1, 0)))
    # lock screw boss + pilot
    bz = 5.0
    yc = -14.0
    y = y.union(m.poly_yz([(yc - 4 - bz, w1 - 0.01), (yc + 4, w1 - 0.01), (yc + 4, w1 + bz), (yc - 4, w1 + bz)], -4.5, 4.5))
    y = y.cut(self_tap(0, yc, w1 + bz, sw, up=(0, 1)))
    return y


# ---------------------------------------------------------------- stick, counterweight
def make_stick(length=stick_len):
    a, c = stick_a, 0.6
    prof = [(-a / 2 + c, 0), (a / 2 - c, 0), (a / 2, c), (a / 2, a - c), (a / 2 - c, a), (-a / 2 + c, a), (-a / 2, a - c), (-a / 2, c)]
    return poly_xz(prof, 0, length)          # lying on a face, along +Y


def make_coupler():
    """sleeve joining two stick segments, 2 lock screws (boom-local, along Y, centred on the joint)"""
    hx = wall + sock / 2
    h = coupler_len / 2
    c = m.box(-hx, hx, -h, h, -hx, hx)
    bz = 5.0
    for yc in (-h / 2, h / 2):
        c = c.union(m.poly_yz([(yc - 4 - bz, hx - 0.01), (yc + 4, hx - 0.01), (yc + 4, hx + bz), (yc - 4, hx + bz)], -4.5, 4.5))
        c = c.cut(self_tap(0, yc, hx + bz, 0, up=(0, 1)))
    return c.cut(m.box(-sock / 2, sock / 2, -h - 1, h + 1, -sock / 2, sock / 2))


cw_in = (50.0, 30.0, 16.0)      # inside of the counterweight box


def make_cw_box():
    ix, iy, iz = cw_in
    t, fl = 2.0, 4.0
    ox, oy = ix + 2 * t, iy + 2 * t
    b = m.box(-ox / 2, ox / 2, -oy / 2, oy / 2, 0, fl + iz)
    b = b.cut(m.box(-ix / 2, ix / 2, -iy / 2, iy / 2, fl, fl + iz + 1))
    # zip-tie tunnels through the floor, across Y (bridges 5.5 wide)
    for xs in (-ix / 2 + 6, ix / 2 - 6):
        b = b.cut(m.box(xs - tie_w / 2, xs + tie_w / 2, -oy / 2 - 1, oy / 2 + 1, 0.8, 0.8 + 1.8))
    return b


def make_cw_lid():
    ix, iy, _ = cw_in
    t = 2.0
    ox, oy = ix + 2 * t, iy + 2 * t
    lid = m.box(-ox / 2, ox / 2, -oy / 2, oy / 2, 0, 1.6)
    # press-fit skirt: 0 clearance (snug), 4 mm deep, 1.2 wall
    sk = m.box(-ix / 2, ix / 2, -iy / 2, iy / 2, 1.59, 5.6).cut(m.box(-ix / 2 + 1.2, ix / 2 - 1.2, -iy / 2 + 1.2, iy / 2 - 1.2, 1.5, 6))
    return lid.union(sk)


# ---------------------------------------------------------------- placement in the head frame
def boom_tf(w, pitch):
    """boom-local (pivot at origin) -> head frame, boom pitched `pitch` deg front-down"""
    return rot_x(w, -pitch).translate((0, yp, zp))


def pt_boom(p, pitch):
    a = math.radians(-pitch)
    y, z = p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a)
    return np.array([p[0], y + yp, z + zp])


def hinge_local(uy):
    """hinge position in boom-local coords for the yoke whose hinge is uy along the stick"""
    return np.array([0.0, uy, stick_w_root - stick_w_yoke])


def yoke_place(w, uy, pitch):
    h = hinge_local(uy)
    return boom_tf(w.translate(tuple(h)), pitch)


def cradle_local(w, tilt):
    """cradle/badge (badge frame) -> yoke-local with the knuckle on the hinge, tilted `tilt`"""
    return rot_x(w.translate((0, -c2.yk, -c2.zk)), tilt)


def cradle_place(w, uy, pitch, tilt):
    return yoke_place(cradle_local(w, tilt), uy, pitch)


def screen_point(uy, pitch, tilt):
    p = screen_b - np.array([0, c2.yk, c2.zk])
    a = math.radians(tilt)
    p = np.array([p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a)])
    return pt_boom(p + hinge_local(uy), pitch)


def view(uy, pitch, tilt):
    s = screen_point(uy, pitch, tilt)
    d = s - eye
    return np.linalg.norm(d), math.degrees(math.atan2(-d[2], d[1]))


def solve(D, down=gaze_down):
    """pitch, uy for a screen centre at distance D, `down` deg below straight ahead; tilt faces the eye"""
    best = None
    for pitch in np.arange(-10, 45.01, 0.25):
        tilt = pitch - down
        # distance is monotonic in uy: bisect
        lo, hi = 20.0, 400.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if view(mid, pitch, tilt)[0] < D:
                lo = mid
            else:
                hi = mid
        dd, ang = view(lo, pitch, tilt)
        err = abs(ang - down)
        if best is None or err < best[0]:
            best = (err, pitch, lo, tilt, dd, ang)
    return best[1:]


def to_print_upright(w):
    """boom-local +Y (along the stick) -> print +Z"""
    return m.to_bed(rot_x(w, 90))


def main():
    base, back, root, yoke = make_base(), make_backing(), make_root(), make_yoke()
    stick, ext, cpl, cwb, cwl = make_stick(), make_stick(ext_len), make_coupler(), make_cw_box(), make_cw_lid()
    for n, w in (("base", base), ("backing", back), ("root", root), ("yoke", yoke), ("stick", stick), ("ext", ext),
                 ("coupler", cpl), ("cw_box", cwb), ("cw_lid", cwl)):
        assert w.val().isValid(), n
        print("%-8s %6.1f cm3" % (n, m.vol(w) / 1000))

    for D in (250, 300, 350, 400, 450):
        pitch, uy, tilt, dd, ang = solve(D)
        print("D %3d: pitch %5.1f  yoke hinge %5.1f mm along the stick  tilt %5.1f  -> %.0f mm, %.1f deg down" % (D, pitch, uy, tilt, dd, ang))

    stl, step = os.path.join(OUT, "stl"), os.path.join(OUT, "step")
    prints = {
        "boom_base": m.to_bed(base),
        "boom_backing": m.to_bed(back),
        "boom_root": to_print_upright(root),
        "boom_yoke": to_print_upright(yoke),
        "boom_stick_220": m.to_bed(stick),
        "boom_stick_150": m.to_bed(ext),
        "boom_coupler": to_print_upright(cpl),
        "counterweight_box": m.to_bed(cwb),
        "counterweight_lid": m.to_bed(cwl),
        "boom_base_screw": m.to_bed(make_base(screws=True)),
        "boom_backing_screw": m.to_bed(rot_x(make_backing_screw(), 180)),
    }
    if "--no-export" not in sys.argv:
        for n, p in prints.items():
            cq.exporters.export(p, os.path.join(stl, n + ".stl"), tolerance=0.02, angularTolerance=0.1)
            cq.exporters.export(p, os.path.join(step, n + ".step"))
    return prints


if __name__ == "__main__":
    main()
