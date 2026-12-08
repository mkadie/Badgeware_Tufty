"""Cradle v2: fitted to the real Tufty 2350 case model (badge_case_solid_w_holes.step).

Badge frame (same as cap_hud_mount.py): X right, Y back (screen face at Y=0), Z up (lanyard tab up).
The badge slides in from the bottom; side rails hug its edges; two top blocks stop the body and sit
behind the lanyard tab; a bridge behind the top edge joins them and carries the hinge knuckle.
The middle of the top edge, the whole back and the front stay open (ports, back buttons, screen,
A/B/C and UP/DOWN). Two 1.75 mm filament pins under the bottom corners lock it.

Prints back-down (bridge/rail backs on the bed), no supports.
Run: python3 cradle_v2.py  -> exports clip, arm, cradle, coupons, assembly (overwrites v1 cradle)
"""
import os, math
import numpy as np
import cadquery as cq
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import cap_hud_mount as m
import selftap as st

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..")
BADGE_STEP = os.path.join(HERE, "badge_case_solid_w_holes.step")

slip = m.slip_clear / 2          # 0.2 per side around the badge
wall = 2.4
y_bed = 18.0                     # back face of rails/blocks/bridge = print bed
x_in_l, x_in_r = 38.0, 40.3      # rail inner edges (right side clears UP/DOWN, x <= 39.3)
x_out = 42.0 + slip + wall       # 44.6
y_front_lip = -2.2               # front of the lips
x_blk = 24.0                     # top blocks from |x| = 24 outward; middle of the top edge is open
z_blk_top = 47.0
k = m.knuckle_r                  # 5.5
kw = m.slot_half - m.joint_clear # knuckle half width 10.05
yk = y_bed - k                   # hinge axis
zk = z_blk_top + k
pin_d = 1.75 + m.joint_clear
# badge screws: the tab's two top corner holes (Pimoroni model: 3.0 mm at x = +/-36, z = 39) screw into the
# top blocks. Chordasaurus self-tap M3 cavity, lead-in at the block face behind the tab, through to the back.
tab_hole_x, tab_hole_z = 36.0, 39.0
# USB-C: the port is on the badge's -X edge (left looking at the screen, right seen from the back), centred
# z = 0, y = 8.7, case opening 11.9 x 4.8. Oversized window through the left rail for a cable's plug.
usb_z_half = 9.0                 # 18 mm along the edge
usb_y_top, usb_y_bot = 2.0, 15.0  # print up is -Y: 9 mm flat bridge at y_top with 45 deg shoulders
usb_bridge = 9.0


def load_badge():
    s = cq.importers.importStep(BADGE_STEP)
    # model: front +Y (plane at y=5.1), tab at -Z  ->  badge frame: front at Y=0 facing -Y, tab up
    return s.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 5.1, 0))


def section_polys(badge, z):
    sl = badge.val().intersect(cq.Solid.makeBox(200, 200, 0.02, cq.Vector(-100, -100, z)))
    polys = []
    for f in sl.Faces():
        if abs(f.normalAt().z) > 0.99 and f.Center().z > z + 0.01:
            # triangulate the face and union the triangles: robust to edge order in the wire
            vs, tris = f.tessellate(0.02, 0.1)
            tri = [Polygon([(vs[i].x, vs[i].y) for i in t]) for t in tris]
            tri = [t.buffer(0.001) for t in tri if t.area > 1e-9]
            if tri:
                polys.append(unary_union(tri))
    return polys


def silhouette(badge, z0, z1, step=0.5):
    polys = []
    for z in np.arange(z0, z1, step):
        polys += section_polys(badge, float(z))
    u = unary_union(polys)
    geoms = u.geoms if hasattr(u, "geoms") else [u]
    return unary_union([Polygon(g.exterior) for g in geoms])   # fill any holes


def wp_from_poly(p, z0, z1):
    out = None
    geoms = p.geoms if hasattr(p, "geoms") else [p]
    for g in geoms:
        if g.area < 0.05:
            continue
        g = g.simplify(0.01)
        pts = []
        for q in list(g.exterior.coords)[:-1]:
            if not pts or (q[0] - pts[-1][0]) ** 2 + (q[1] - pts[-1][1]) ** 2 > 1e-4:
                pts.append(q)
        if (pts[0][0] - pts[-1][0]) ** 2 + (pts[0][1] - pts[-1][1]) ** 2 < 1e-4:
            pts.pop()
        w = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)
        for h in g.interiors:
            w = w.cut(cq.Workplane("XY").workplane(offset=z0 - 1).polyline(list(h.coords)[:-1]).close().extrude(z1 - z0 + 2))
        out = w if out is None else out.union(w)
    return out


def make_cradle(badge):
    bb = badge.val().BoundingBox()
    # body only (below the tab): find the top of the body = where sections get wider than the tab
    z_body_top = 32.0
    z_body_bot = bb.zmin
    sil = silhouette(badge, z_body_bot + 0.05, z_body_top)
    cav = sil.simplify(0.03).buffer(slip, join_style=2).simplify(0.02)
    parts = []
    for sgn, x_in in ((1, x_in_r), (-1, x_in_l)):
        r = sbox(min(sgn * x_in, sgn * x_out), y_front_lip, max(sgn * x_in, sgn * x_out), y_bed)
        r = r.difference(cav)
        # front lip underside at 45 deg, tangent to the edge round (print up = -Y)
        cx = [(x, y) for x, y in cav.exterior.coords if sgn * x > 36 and y < 3]
        c = max(sgn * x - y for x, y in cx)                       # line: y = sgn*x - c
        half = Polygon([(sgn * xx, xx - c) for xx in (20.0, 60.0)] + [(sgn * 60.0, 100.0), (sgn * 20.0, 100.0)]).buffer(0)
        cut = half.intersection(sbox(min(sgn * 30, sgn * 50), -10, max(sgn * 30, sgn * 50), 3.0))
        r = r.difference(cut)
        print("side %+d: front lip line c=%.2f" % (sgn, c))
        # keep the outer wall whole
        r = r.union(sbox(min(sgn * (x_out - wall), sgn * x_out), y_front_lip, max(sgn * (x_out - wall), sgn * x_out), y_bed))
        parts.append(wp_from_poly(r, z_body_bot - 4.0, z_body_top + slip))
    # top blocks behind the tab, and the bridge
    tab_back = 5.9 + slip              # tab is model y -0.8..0.8 -> badge frame y 4.3..5.9
    for sgn in (1, -1):
        parts.append(cq.Workplane("XY").box(x_out - x_blk, y_bed - tab_back, z_blk_top - (z_body_top + slip), centered=False)
                     .translate((x_blk if sgn > 0 else -x_out, tab_back, z_body_top + slip)))
    y_br = yk - 1.0
    parts.append(cq.Workplane("XY").box(2 * x_blk + 0.02, y_bed - y_br, z_blk_top - (z_body_top + slip), centered=False)
                 .translate((-x_blk - 0.01, y_br, z_body_top + slip)))
    # knuckle: circle, quadrant toward bed/outward cut to a 45 deg chord, merged into the bridge
    prof = cq.Workplane("YZ").center(yk, zk).circle(k).extrude(kw, both=True)
    prof = prof.union(m.poly_yz([(y_br, z_blk_top - 1), (y_bed, z_blk_top - 1), (y_bed, zk), (y_br, zk)], -kw, kw))
    chord = m.poly_yz([(yk, zk + k), (y_bed, zk), (y_bed + 5, zk), (y_bed + 5, zk + k + 5), (yk, zk + k + 5)], -kw - 1, kw + 1)
    prof = prof.cut(chord)
    parts.append(prof)
    c = parts[0]
    for p in parts[1:]:
        c = c.union(p)
    # bolt hole, teardrop pointing print-up (-Y)
    rb = m.bolt_hole / 2
    c = c.cut(cq.Workplane("YZ", origin=(-kw - 1, 0, 0)).center(yk, zk).circle(rb).extrude(2 * kw + 2))
    c = c.cut(m.poly_yz([(yk - rb * 0.7071, zk - rb * 0.7071), (yk - rb * 1.4142, zk), (yk - rb * 0.7071, zk + rb * 0.7071)], -kw - 1, kw + 1))
    # tab slot: tab + clearance (it sits in front of the blocks; nothing in front of it)
    # pin bosses on the outside of each rail near the bottom, 45 deg underside to the bed
    z_pin = z_body_bot - slip - pin_d / 2 - 0.1
    y_pin = 4.0
    for sgn in (1, -1):
        xo, xb = sgn * x_out, sgn * (x_out + 2.6)
        boss = Polygon([(xo, y_pin - 3), (xb, y_pin - 3), (xb, y_pin + 3), (xo, y_pin + 3 + 2.6)]).buffer(0)
        c = c.union(wp_from_poly(boss, z_pin - 3.0, z_pin + 3.0))
        # diamond hole along X from the boss face to the inner rail face
        hole = (cq.Workplane("YZ", origin=(sgn * (x_out + 3.0), 0, 0)).center(y_pin, z_pin)
                .polygon(4, pin_d * math.sqrt(2)).extrude(-sgn * (x_out + 3.0 - 30)))
        c = c.cut(hole)
    # badge screw holes: self-tap from the block face (y = tab_back) through the back (y = y_bed); vertical in print
    for sgn in (1, -1):
        L = y_bed - tab_back + 0.3
        h = st._along_z(L).rotate((0, 0, 0), (1, 0, 0), -90).translate((sgn * tab_hole_x, tab_back, tab_hole_z))
        c = c.cut(h)
        # 0.4 x 45 deg mouth on the bed face for elephant foot
        c = c.cut(cq.Workplane("XZ", origin=(0, y_bed + 0.01, 0)).center(sgn * tab_hole_x, tab_hole_z)
                  .circle(st.R + 0.41).workplane(offset=0.42).circle(st.R - 0.01).loft())
    # USB-C window through the left rail
    sh = (2 * usb_z_half - usb_bridge) / 2
    y_sh = usb_y_top + sh
    prof = [(usb_y_bot, -usb_z_half), (y_sh, -usb_z_half), (usb_y_top, -usb_bridge / 2),
            (usb_y_top, usb_bridge / 2), (y_sh, usb_z_half), (usb_y_bot, usb_z_half)]
    c = c.cut(m.poly_yz(prof, -x_out - 2, -x_in_l + 0.5))
    return c, z_pin, y_pin, z_body_bot


def in_head(w, tilt):
    return w.translate((0, m.y_ax - yk, m.z_ax - zk)).rotate((0, m.y_ax, m.z_ax), (1, m.y_ax, m.z_ax), tilt)


def main():
    badge = load_badge()
    cradle, z_pin, y_pin, zbb = make_cradle(badge)
    assert cradle.val().isValid()
    print("cradle volume %.1f cm3" % (m.vol(cradle) / 1000))
    print("cradle/badge overlap %.3f mm3" % m.inter(cradle, badge))
    clip, arm = m.make_clip(), m.make_arm()
    for t in (0, 15, 30, 45, 60, 75, -10):
        cr, bd = in_head(cradle, t), in_head(badge, t)
        print("tilt %4d: cradle/arm %.2f cradle/clip %.2f badge/arm %.2f badge/clip %.2f" % (
            t, m.inter(cr, arm), m.inter(cr, clip), m.inter(bd, arm), m.inter(bd, clip)))
    stl, step = os.path.join(OUT, "stl"), os.path.join(OUT, "step")
    to_print = lambda w: m.to_bed(w.rotate((0, 0, 0), (1, 0, 0), -90))   # back (+Y) down on the bed
    cradle_p = to_print(cradle)
    coupon = to_print(cradle.intersect(m.box(28, 60, -10, 40, 14, 70)))
    for n, p in (("cradle", cradle_p), ("coupon_cradle_corner", coupon)):
        cq.exporters.export(p, os.path.join(stl, n + ".stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(p, os.path.join(step, n + ".step"))
    asm = cq.Assembly(name="cap_hud_mount")
    asm.add(clip, name="brim_clip", color=cq.Color(0.95, 0.5, 0.1))
    asm.add(arm, name="arm", color=cq.Color(0.2, 0.6, 0.9))
    asm.add(in_head(cradle, 30), name="cradle_tilt30", color=cq.Color(0.3, 0.8, 0.3))
    asm.add(in_head(badge, 30), name="tufty_tilt30", color=cq.Color(0.6, 0.6, 0.6))
    asm.save(os.path.join(step, "assembly_tilt30.step"))
    print("pin hole at z=%.2f y=%.2f, body bottom z=%.2f" % (z_pin, y_pin, zbb))


if __name__ == "__main__":
    main()
