"""
Cap-brim HUD mount for the Pimoroni Badgeware Tufty 2350 (+ STEM kit Multi-Sensor Stick).

Parts (all print without supports, flat face on the bed, delivered in print orientation):
  brim_clip     C-clamp that slides onto the front edge of the cap brim; magnet face in front.
  arm           Magnet plate that snaps onto the clip, a column forward, and the hinge prongs.
  cradle        Holds the badge (slides in from the right), the hinge knuckle on top, and a
                slot for the Multi-Sensor Stick on its left side. Filament pin locks the badge.
  coupon_*      Quick fit tests: one corner of the cradle, one slice of the clip.

Assembled frame (mm): X = wearer's right, Y = forward (away from the face), Z = up.
Brim mid-plane at Z = 0, brim front edge just behind Y = 0.

Hardware: 4 x 10 x 3 mm disc magnets (N52 or N42), 1 x M3 x 30 socket screw (threads into the
arm's right prong, a Chordasaurus self-tap hole), one 18 mm piece of 1.75 mm filament (badge lock pin).

Everything that depends on the real badge or cap is a parameter at the top. Measure, edit,
re-run:  python3 cap_hud_mount.py   (needs: pip install cadquery)
"""
import math, os, sys
import cadquery as cq
import selftap as st

# ---------------------------------------------------------------- parameters
joint_clear = 0.15     # TOTAL clearance for glued / pressed joints (magnet pockets)
slip_clear = 0.40      # TOTAL clearance where the badge and the stick slide in

# cap brim -- MEASURE: thickness at the front edge, with a caliper, not squeezed
brim_t = 4.0           # mm
clip_w = 48.0          # clip width along the brim edge
jaw_t = 3.0            # jaw thickness
jaw_len = 30.0         # how far the jaws reach back over the brim
spine_t = 5.0          # thickness of the clip's front (magnet) wall
plate_drop = 16.0      # how far the magnet plate hangs below the lower jaw
tooth_h = 0.5          # grip teeth on the jaw faces (adds this much squeeze per jaw)

# arm
reach = 25.0           # magnet face -> hinge axis, forward. Longer = screen further from the eyes
col_half_w = 16.4      # arm column half width (outer face of the hinge prongs)
knuckle_r = 5.5
bolt_hole = 3.3        # M3 friction hinge

# badge -- Pimoroni lists 84 x 76 x 20 mm "with case". Edge radius is a guess: MEASURE.
bw, bh, bd = 84.0, 76.0, 20.0
back_edge_r = 5.0      # radius where the back case meets the edge
front_lip = 2.5        # how far the cradle lips reach over the front bezel
wall = 2.4             # cradle wall
bottom_stub = 12.0     # length of the bottom-left lip (keeps clear of button A)

# magnets
mag_d, mag_t = 10.0, 3.0
mag_x = 13.0           # magnets at X = +-mag_x

# multi-sensor stick: 52 x 7.9 x 4.2 mm (Pimoroni, incl. connectors)
stick_w, stick_h, stick_len = 7.9, 4.2, 52.0

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# ---------------------------------------------------------------- helpers
def poly_yz(pts, x0, x1):
    """polygon in (Y,Z) extruded along X from x0 to x1"""
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)

def poly_xy(pts, z0, z1):
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0)

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def teardrop_y(xc, zc, d, y0, depth, point="+x"):
    """pocket along -Y from face y0 (depth>0 -> toward -Y), teardrop point toward +X"""
    r = d / 2
    wp = cq.Workplane("XZ", origin=(0, y0, 0))          # local u=X, v=Z, normal -Y
    c = wp.center(xc, zc).circle(r).extrude(depth)
    s = 1 if point == "+x" else -1
    tri = (cq.Workplane("XZ", origin=(0, y0, 0))
           .polyline([(xc + s * r * 0.7071, zc - r * 0.7071), (xc + s * r * 1.4142, zc),
                      (xc + s * r * 0.7071, zc + r * 0.7071)]).close().extrude(depth))
    return c.union(tri)

def to_bed(wp):
    bb = wp.val().BoundingBox()
    return wp.translate((-bb.xmin, -bb.ymin, -bb.zmin))

def vol(wp):
    return sum(s.Volume() for s in wp.vals())

# ---------------------------------------------------------------- shared numbers
z_top = brim_t / 2 + jaw_t                 # top of clip/arm plate
z_bot = -brim_t / 2 - jaw_t - plate_drop   # bottom of clip/arm plate
z_mag = (z_top + z_bot) / 2 + 4            # magnet centres
z_rid = z_bot + 5.0                        # V ridge centre
rid_h = 2.0                                # ridge height (half base)

# ---------------------------------------------------------------- brim clip
def make_clip():
    bt2 = brim_t / 2
    y_in = -spine_t                         # inner (brim side) face of the spine
    y_tip = y_in - jaw_len
    lead = 1.5                              # 45 deg lead-in at the jaw tips
    g = 1.2                                 # 45 deg gussets in the inner corners
    pts = [
        (y_tip, z_top), (0, z_top), (0, z_bot), (y_in, z_bot),
        (y_in, -bt2 - jaw_t), (y_tip, -bt2 - jaw_t),
        (y_tip, -bt2 - lead), (y_tip + lead, -bt2),
        (y_in - g, -bt2), (y_in, -bt2 + g),
        (y_in, bt2 - g), (y_in - g, bt2),
        (y_tip + lead, bt2), (y_tip, bt2 + lead),
    ]
    clip = poly_yz(pts, -clip_w / 2, clip_w / 2)
    # grip teeth (45 deg triangles) on both jaw faces
    for yt in (y_in - 8, y_in - 16, y_in - 24):
        for sgn in (1, -1):
            zf = sgn * bt2
            tri = [(yt - tooth_h, zf), (yt, zf - sgn * tooth_h), (yt + tooth_h, zf)]
            clip = clip.union(poly_yz(tri, -clip_w / 2, clip_w / 2))
    # V ridge on the front face (locates the arm vertically)
    clip = clip.union(poly_yz([(-0.01, z_rid - rid_h), (rid_h, z_rid), (-0.01, z_rid + rid_h)],
                              -clip_w / 2 + 2, clip_w / 2 - 2))
    # magnet pockets in the front face (teardrop point = print up = +X)
    for xm in (-mag_x, mag_x):
        clip = clip.cut(teardrop_y(xm, z_mag, mag_d + joint_clear, 0.01, mag_t + 0.1 + 0.01))
    # deboss "N" / "S" hint above the pockets? keep it simple: a polarity dot on the left pocket
    clip = clip.cut(box(-mag_x - 0.6, -mag_x + 0.6, -0.6, 0.01, z_top - 2.5, z_top - 1.3))
    return clip

# ---------------------------------------------------------------- arm
y_ax = spine_t + reach                     # hinge axis (arm frame = assembled frame)
z_ax = z_bot + knuckle_r
slot_half = 10.2                           # cradle knuckle is 20.1 wide, 0.15 gap each side
slot_depth = 13.0                          # slot floor this far behind the axis

def make_arm():
    p = 5.0                                # plate thickness
    plate = box(-clip_w / 2, clip_w / 2, 0, p, z_bot, z_top)
    k = knuckle_r
    col = poly_yz([(p - 0.01, z_ax - k), (y_ax, z_ax - k), (y_ax + k, z_ax), (y_ax, z_ax + k),
                   (p + 10, z_ax + k), (p - 0.01, z_ax + k + 10)], -col_half_w, col_half_w)
    arm = plate.union(col)
    # V groove for the clip ridge: a little bigger and deeper so the faces still meet
    gh = rid_h + 0.2
    arm = arm.cut(poly_yz([(-0.01, z_rid - gh - 0.05), (gh, z_rid), (-0.01, z_rid + gh + 0.05)],
                          -clip_w / 2, clip_w / 2))
    # magnet pockets, open on the mating face (print bed face). Their ceiling is a 45 deg cone
    # (no 10 mm bridge), so each pocket gets a boss on the back of the plate to hold the cone.
    rp = (mag_d + joint_clear) / 2
    for xm in (-mag_x, mag_x):
        boss = cq.Workplane().add(cq.Solid.makeCone(rp + 2.5 + 3.0, rp + 2.5, 3.0,
                                  cq.Vector(xm, p - 0.01, z_mag), cq.Vector(0, 1, 0)))
        boss = boss.union(cq.Workplane("XZ", origin=(0, p, 0)).center(xm, z_mag).circle(rp + 5.5).extrude(1.0))
        arm = arm.union(boss.intersect(box(-clip_w / 2, clip_w / 2, 0, 20, z_bot, z_top)))
    for xm in (-mag_x, mag_x):
        arm = arm.cut(cq.Workplane().add(cq.Solid.makeCone(rp, 0.0, rp,
                      cq.Vector(xm, mag_t + 0.1, z_mag), cq.Vector(0, 1, 0))))
        arm = arm.cut(cq.Workplane("XZ", origin=(0, 0.01 + mag_t + 0.1, 0)).center(xm, z_mag)
                      .circle((mag_d + joint_clear) / 2).extrude(mag_t + 0.1 + 0.01))
        # 0.4 x 45 mouth chamfer against elephant foot
        arm = arm.cut(cq.Workplane().add(cq.Solid.makeCone(
            (mag_d + joint_clear) / 2 + 0.4, (mag_d + joint_clear) / 2, 0.4,
            cq.Vector(xm, -0.001, z_mag), cq.Vector(0, 1, 0))))
    # slot for the cradle knuckle
    arm = arm.cut(box(-slot_half, slot_half, y_ax - slot_depth, y_ax + k + 1, z_ax - k - 1, z_ax + k + 20))
    # hinge screw (M3 x 30): counterbored clearance hole in the left prong, Chordasaurus self-tap cavity in the
    # right prong (selftap.py), so no nut. Teardrops point +Y (print up).
    r = bolt_hole / 2
    hole = cq.Workplane("YZ", origin=(-col_half_w - 1, 0, 0)).center(y_ax, z_ax).circle(r).extrude(col_half_w + 1 + slot_half + 0.5)
    tip = poly_yz([(y_ax + r * 0.7071, z_ax - r * 0.7071), (y_ax + r * 1.4142, z_ax),
                   (y_ax + r * 0.7071, z_ax + r * 0.7071)], -col_half_w - 1, slot_half + 0.5)
    arm = arm.cut(hole.union(tip))
    arm = arm.cut(st.counterbore_x(y_ax, z_ax, -col_half_w, 2.5, 6.4, up=(1, 0)))
    arm = arm.cut(st.self_tap_x(y_ax, z_ax, slot_half - 0.01, col_half_w + 0.01, up=(1, 0)))
    return arm

# ---------------------------------------------------------------- cradle (badge frame)
s = slip_clear / 2
zt = bh / 2 + s + wall                    # top of the top rail
yk = 9.0                                  # hinge axis in the badge frame
zk = zt + knuckle_r
y_back = bd + s + 2.0                      # back of the rails

def back_lip_yz(z_sign=1):
    """45 deg lip tangent to the badge's back edge radius (+s), in (Y,Z); top (z_sign=1) or bottom"""
    rb = back_edge_r + s
    yc, zc = bd - back_edge_r, bh / 2 - back_edge_r
    k = math.sqrt(2) * rb
    zedge = bh / 2 + s
    y1 = yc + k - (zedge - zc)
    z1 = zc + k - (y_back - yc)
    pts = [(y1, zedge), (y_back, zedge), (y_back, z1)]
    return [(y, z_sign * z) for y, z in pts]

def rail_profile_yz(z_sign=1):
    zi = bh / 2 + s
    wallp = [(-1.6, zi), (y_back, zi), (y_back, zi + wall), (-1.6, zi + wall)]
    lipp = [(-1.6, bh / 2 - front_lip), (-s, bh / 2 - front_lip), (-s, zi + 0.01), (-1.6, zi + 0.01)]
    f = lambda pts: [(y, z_sign * z) for y, z in pts]
    return f(wallp), f(lipp), back_lip_yz(z_sign)

def make_cradle():
    x_l = -(bw / 2 + s + wall)
    x_r = bw / 2 + s + 3.2
    # top rail
    parts = [poly_yz(p, x_l, x_r) for p in rail_profile_yz(1)]
    # bottom-left stub
    parts += [poly_yz(p, x_l, -bw / 2 + bottom_stub) for p in rail_profile_yz(-1)]
    # left rail: same profile turned 90 deg, in (X,Y) extruded along Z
    xi = -(bw / 2 + s)
    z0, z1 = -(bh / 2 + s + wall), bh / 2 + s + wall
    parts.append(poly_xy([(xi - wall, -1.6), (xi, -1.6), (xi, y_back), (xi - wall, y_back)], z0, z1))
    parts.append(poly_xy([(xi + 0.01, -1.6), (-bw / 2 + front_lip, -1.6), (-bw / 2 + front_lip, -s), (xi + 0.01, -s)], z0, z1))
    lip_top = back_lip_yz(1)                     # reuse: (Y,Z) of the top lip -> (X,Y) for the left lip
    parts.append(poly_xy([(-(z - bh / 2 + bw / 2), y) for y, z in lip_top], z0, z1))
    c = parts[0]
    for p in parts[1:]:
        c = c.union(p)
    # hinge knuckle: block from the bed (Y = -1.6) up, gable around the axis (print up = +Y)
    k = knuckle_r
    kw = slot_half - joint_clear                 # 10.05
    kn = poly_yz([(-1.6, zt - 0.5), (yk, zt - 0.5), (yk + k, zk), (yk, zk + k), (-1.6, zk + k)], -kw, kw)
    c = c.union(kn)
    r = bolt_hole / 2
    c = c.cut(cq.Workplane("YZ", origin=(-kw - 1, 0, 0)).center(yk, zk).circle(r).extrude(2 * kw + 2))
    c = c.cut(poly_yz([(yk + r * 0.7071, zk - r * 0.7071), (yk + r * 1.4142, zk),
                       (yk + r * 0.7071, zk + r * 0.7071)], -kw - 1, kw + 1))
    # lock-pin boss at the right end of the top rail + 1.9 mm diamond hole (filament pin)
    xp = bw / 2 + s + 1.05
    c = c.union(box(bw / 2 - 4, x_r, -1.6, 10.0, zt - 0.5, zt + 6))
    pin_d = 1.75 + joint_clear
    c = c.cut(cq.Workplane("XY", origin=(xp, 6.0, bh / 2 - 12)).polygon(4, pin_d * math.sqrt(2)).extrude(30))
    # stick holder on the outside of the left rail: a card guide. The stick lies flat
    # (parts facing the back / print up), PCB edges under two 45 deg lips, slides in along Z.
    xo = xi - wall                               # outer face of the left rail
    sw = stick_w + slip_clear                    # 8.3
    pcb = 1.6
    yb = -0.4                                    # board rests here (1.2 mm floor on the bed)
    yl = yb + pcb + slip_clear / 2 + 0.6         # lip tip height
    zs0 = -bh / 2 - s - wall
    zs1 = zs0 + stick_len + 2
    xw = xo - sw                                 # inner face of the outer wall
    c = c.union(poly_xy([(xo + 0.01, -1.6), (xw - 1.2, -1.6), (xw - 1.2, yl + 2.0), (xw, yl + 2.0),
                         (xw, yb), (xo + 0.01, yb)], zs0, zs1))
    for x_face, sgn in ((xo, -1), (xw, 1)):      # lips: triangles, 45 deg both faces
        c = c.union(poly_xy([(x_face, yl - 0.6), (x_face + sgn * 0.6, yl), (x_face, yl + 0.6)], zs0, zs1))
    # end stop at the bottom so the stick cannot slide out downwards (a 45 deg ramp, print-safe)
    c = c.union(poly_xy([(xo + 0.01, yb - 0.01), (xw, yb - 0.01), (xw, yb + 1.2), (xo + 0.01, yb + 1.2)], zs0, zs0 + 1.6))
    return c

def cradle_in_head_frame(c, tilt_deg=0.0):
    """place the cradle so its hinge axis meets the arm's, then tilt (+ = badge bottom forward)"""
    c = c.translate((0, y_ax - yk, z_ax - zk))
    return c.rotate((0, y_ax, z_ax), (1, y_ax, z_ax), tilt_deg)

# ---------------------------------------------------------------- build, check, export
def inter(a, b):
    try:
        r = a.intersect(b)
        return vol(r)
    except Exception:
        return -1

def main():
    clip, arm, cradle = make_clip(), make_arm(), make_cradle()
    for n, p in (("clip", clip), ("arm", arm), ("cradle", cradle)):
        assert p.val().isValid(), n
        print("%-7s volume %7.1f cm3" % (n, vol(p) / 1000))
    print("interference clip/arm: %.3f mm3" % inter(clip, arm))
    for t in (0, 15, 30, 45, 60, 75, -10):
        cr = cradle_in_head_frame(cradle, t)
        print("tilt %4d: cradle/arm %.3f  cradle/clip %.3f mm3" % (t, inter(cr, arm), inter(cr, clip)))

    stl, step = os.path.join(OUT, "stl"), os.path.join(OUT, "step")
    os.makedirs(stl, exist_ok=True); os.makedirs(step, exist_ok=True)
    # print orientations
    clip_p = to_bed(clip.rotate((0, 0, 0), (0, 1, 0), -90))           # +X up: profile flat on the bed
    arm_p = to_bed(arm.rotate((0, 0, 0), (1, 0, 0), 90))              # mating face down, column up
    cradle_p = to_bed(cradle.rotate((0, 0, 0), (1, 0, 0), 90))        # front (screen side) down
    coupon_corner = to_bed(cradle.intersect(box(-60, -24, -5, 40, 20, 60)).rotate((0, 0, 0), (1, 0, 0), 90))
    coupon_clip = to_bed(clip.intersect(box(-clip_w / 2, -clip_w / 2 + 8, -60, 10, -60, 20)).rotate((0, 0, 0), (0, 1, 0), -90))
    for n, p in (("brim_clip", clip_p), ("arm", arm_p), ("cradle", cradle_p),
                 ("coupon_cradle_corner", coupon_corner), ("coupon_brim_slice", coupon_clip)):
        cq.exporters.export(p, os.path.join(stl, n + ".stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(p, os.path.join(step, n + ".step"))
    asm = cq.Assembly(name="cap_hud_mount")
    asm.add(clip, name="brim_clip", color=cq.Color(0.95, 0.5, 0.1))
    asm.add(arm, name="arm", color=cq.Color(0.2, 0.6, 0.9))
    asm.add(cradle_in_head_frame(cradle, 30), name="cradle_tilt30", color=cq.Color(0.3, 0.8, 0.3))
    asm.add(cradle_in_head_frame(box(-bw / 2, bw / 2, 0, bd, -bh / 2, bh / 2), 30).translate((0, 0, 0))
            if False else cradle_in_head_frame(box(-bw / 2, bw / 2, 0, bd, -bh / 2, bh / 2).translate((0, 0, 0)), 30),
            name="badge_envelope", color=cq.Color(0.6, 0.6, 0.6, 0.4))
    asm.save(os.path.join(step, "assembly_tilt30.step"))
    print("exported to", OUT)

if __name__ == "__main__":
    main()
