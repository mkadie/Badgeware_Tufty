"""Accessories for the cap HUD mount (CadQuery 2.x).

stick_sled  - stick-on / sew-on holder for the Pimoroni Multi-Sensor Stick (tilt sensor).
              Flat base for VHB tape, 4 sewing / zip-tie holes, both Qw/ST ends open.
pad_holder  - holder for the Pimoroni Qw/ST Pad (button pad), plugs into the stick's spare
              Qw/ST port. Two M2.5 screws, strap slots for a 20 mm strap (wrist, arm rest,
              thigh), top edge open so the Qw/ST cables can leave any way.

Both print base down, no supports. Run: python3 accessories.py  (writes ../stl, ../step)
"""
import os
import cadquery as cq

joint_clear = 0.15     # TOTAL clearance, snug fit (stick width)
slip_clear = 0.40      # TOTAL clearance, locating fit (pad outline)

# --- Multi-Sensor Stick (Pimoroni listing: 52 x 7.9 x 4.2 mm incl. connectors) ---
stick_w = 7.9
stick_board_t = 1.6    # MEASURE: PCB thickness. Slot is board + 0.1
sled_len = 36.0        # holds the middle of the stick; both connector ends stay free
sled_base_t = 1.6
sled_rail_h = 1.0      # two edge rails lift the board, middle stays clear for parts
sled_wall = 1.6
sled_lip = 0.6         # 45 deg lip over each board edge
sled_flange = 5.0      # tape / sewing flange each side

# --- Qw/ST Pad (Pimoroni listing: 58 x 25 x 6.7 mm, top corners r3, bottom r10,
#     M2.5 holes 3 mm in from the top corners, 52 mm apart) ---
pad_w, pad_h = 58.0, 25.0
pad_r_top, pad_r_bot = 3.0, 10.0
pad_hole_x, pad_hole_in = 26.0, 3.0
pad_board_t = 1.6      # MEASURE
pad_standoff = 4.0     # clears parts and Qw/ST plugs on the back
pad_floor_t = 2.0
pad_wall = 2.0
strap_w = 20.0         # strap width the slots take
pad_ear = 9.0          # ear beyond the wall each side, holds a strap slot
m25_tap = 2.2          # M2.5 self-tapping into plastic


def to_bed(wp):
    bb = wp.val().BoundingBox()
    return wp.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def make_stick_sled():
    cw = stick_w + joint_clear              # channel width, snug
    hw = cw / 2
    z_seat = sled_base_t + sled_rail_h
    z_slot = z_seat + stick_board_t + 0.1
    z_lip = z_slot + sled_lip               # lip underside rises at 45 deg
    z_top = z_lip + 0.8
    xo = hw + sled_wall                     # outer face of the walls
    xf = xo + sled_flange
    # cross-section in XZ (one side mirrored), extruded along Y
    half = [(0, 0), (xf, 0), (xf, sled_base_t), (xo, sled_base_t), (xo, z_top),
            (hw - sled_lip, z_top), (hw - sled_lip, z_lip), (hw, z_slot), (hw, z_seat),
            (hw - 1.0, z_seat), (hw - 1.0, sled_base_t), (0, sled_base_t)]
    pts = half + [(-x, z) for x, z in reversed(half)][1:-1]
    body = (cq.Workplane("XZ").polyline(pts).close().extrude(sled_len / 2, both=True))
    # 45 deg lead-in on the lips at both ends so the board slides in
    for sgn in (1, -1):
        y = sgn * sled_len / 2
        cut = (cq.Workplane("XY").polyline([(-hw - 0.8, y), (hw + 0.8, y),
                                             (hw - sled_lip, y - sgn * 1.4),
                                             (-hw + sled_lip, y - sgn * 1.4)]).close()
               .extrude(z_top + 1).translate((0, 0, z_slot)))
        body = body.cut(cut)
    # 4 sewing / zip-tie holes in the flanges
    for x in (xo + sled_flange / 2, -(xo + sled_flange / 2)):
        for y in (sled_len / 2 - 4, -(sled_len / 2 - 4)):
            body = body.cut(cq.Workplane("XY").center(x, y).circle(1.25).extrude(5))
    return body


def pad_outline(off):
    """Pad outline grown by off. Top edge at +Y (r3 corners), bottom at -Y (r10)."""
    w, h = pad_w / 2 + off, pad_h / 2 + off
    rt, rb = pad_r_top + off, pad_r_bot + off
    s = (cq.Workplane("XY").moveTo(-w + rt, h).lineTo(w - rt, h)
         .threePointArc((w - rt + rt * 0.7071, h - rt + rt * 0.7071), (w, h - rt))
         .lineTo(w, -h + rb)
         .threePointArc((w - rb + rb * 0.7071, -h + rb - rb * 0.7071), (w - rb, -h))
         .lineTo(-w + rb, -h)
         .threePointArc((-w + rb - rb * 0.7071, -h + rb - rb * 0.7071), (-w, -h + rb))
         .lineTo(-w, h - rt)
         .threePointArc((-w + rt - rt * 0.7071, h - rt + rt * 0.7071), (-w + rt, h))
         .close())
    return s


def make_pad_holder():
    s = slip_clear / 2
    z_seat = pad_floor_t + pad_standoff
    z_wall = z_seat + pad_board_t + 0.6
    xo = pad_w / 2 + s + pad_wall
    fx = xo + pad_ear
    fy = pad_h / 2 + s + pad_wall
    floor = (cq.Workplane("XY").rect(2 * fx, 2 * fy).extrude(pad_floor_t)
             .edges("|Z").fillet(4.0))
    # wall around the bottom half only; top half open for Qw/ST cables
    ring = (pad_outline(s + pad_wall).extrude(z_wall)
            .cut(pad_outline(s).extrude(z_wall)))
    lower = cq.Workplane("XY").box(2 * fx, fy + 0.0, z_wall, centered=(True, False, False)) \
        .translate((0, -fy, 0))
    body = floor.union(ring.intersect(lower))
    # ledge 1 mm wide under the bottom curve of the board
    ledge = (pad_outline(s).extrude(z_seat).cut(pad_outline(s - 1.2).extrude(z_seat)))
    ledge = ledge.intersect(cq.Workplane("XY").box(2 * fx, fy, z_seat,
                                                   centered=(True, False, False))
                            .translate((0, -fy - 4.0, 0)))
    body = body.union(ledge)
    # standoffs at the two mounting holes
    hy = pad_h / 2 - pad_hole_in
    for x in (pad_hole_x, -pad_hole_x):
        body = body.union(cq.Workplane("XY").center(x, hy).circle(2.8).extrude(z_seat))
        body = body.cut(cq.Workplane("XY").center(x, hy).circle(m25_tap / 2)
                        .extrude(z_seat + 1))
    # floor opening under the board: clears parts and plugs on the back, cables can drop out
    body = body.cut(cq.Workplane("XY").center(0, 3.0).rect(40.0, 18.0)
                    .extrude(pad_floor_t + 1).translate((0, 0, -0.5)))
    # strap slots in the ears
    for x in (xo + pad_ear / 2, -(xo + pad_ear / 2)):
        body = body.cut(cq.Workplane("XY").center(x, 0).rect(3.0, strap_w + 1.0)
                        .extrude(pad_floor_t + 1).translate((0, 0, -0.5)))
    return body


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    stl = os.path.join(here, "..", "stl")
    stp = os.path.join(here, "..", "step")
    for name, part in (("stick_sled", make_stick_sled()), ("pad_holder", make_pad_holder())):
        part = to_bed(part)
        v = part.val()
        bb = v.BoundingBox()
        print("%-11s valid=%s vol=%.2f cm3 size=%.1f x %.1f x %.1f" % (
            name, v.isValid(), v.Volume() / 1000, bb.xlen, bb.ylen, bb.zlen))
        cq.exporters.export(part, os.path.join(stl, name + ".stl"), tolerance=0.02,
                            angularTolerance=0.1)
        cq.exporters.export(part, os.path.join(stp, name + ".step"))


if __name__ == "__main__":
    main()
