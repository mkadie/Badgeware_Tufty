"""Stick bay: a closed holder for the Pimoroni Multi-Sensor Stick (the kit's
IMU board) with a press-fit cover and a Qw/ST cable window at each end, so a
lead can go in one end and out the other.

The stick sits snug between the side walls on two edge rails. The cover's two
side skirts press into the bay and bear on the board's long edges over the
middle, clear of the Qw/ST connectors at the ends.

Print: bay floor down, cover top face down. No supports. Metric.
Mount: on the badge (Dec 8): an ear at each end, 72 mm apart like the badge's two top corner holes.
Slide the badge into the cradle, lay the closed bay on the badge's top strip and drive 2 x M3 x 14
through ear + badge into the cradle's self-tap holes (cradle_v2.tab_hole_*). Elsewhere: VHB tape
under the flat floor, or 2 x M3 through the ears.
Slot option: step/stick_bay_cutter.step is the bay outline + joint_clear/2 (body only, not the ears);
subtract it from any printed part in CAD to make a pocket the bay drops into.

Run: python3 stick_bay.py   (CadQuery 2.x)
"""
import os
import cadquery as cq

# --- measure / tune -------------------------------------------------------
stick_l, stick_w = 52.0, 7.9   # Pimoroni listing: 52 x 7.9 x 4.2 mm incl. connectors
stick_board_t = 1.6            # MEASURE: PCB thickness
parts_h = 2.6                  # tallest part above the board (4.2 overall - 1.6)
under_gap = 1.0                # edge rails lift the board this much off the floor
rail_w = 1.0                   # edge rail width under each long edge
joint_clear = 0.15             # total: snug across the width
end_slip = 0.4                 # total: along the length
lid_fit = 0.0                  # total, skirts to bay: 0 = press fit; 0.05-0.1 if too tight
clamp = 0.10                   # skirts press this far onto the board edges
skirt_t = 0.8                  # skirt = clamp strip width on each board edge
conn_clear = 7.0               # keep the skirts' clamp this far from each end (Qw/ST plugs)
wall, floor_t, lid_t = 1.6, 1.6, 1.6
m3 = 3.4                       # M3 clearance hole in the ears
ear_x = 36.0                   # screw holes at x = +-ear_x: the badge's top corner holes (cradle_v2.tab_hole_x)
ear_t = 2.4                    # end ear thickness (floor level, under the cable windows)
ear_end = 4.0                  # ear runs this far past the hole centre
badge_tab_y = 4.3              # badge frame: front face of the badge's top tab (the strip with the corner holes)
badge_hole_z = 39.0            # badge frame: hole centres (cradle_v2.tab_hole_z); the bay centres on them
screw_len = 14.0               # M3 x 14: ear 2.4 + tab 1.6 + about 10 mm into the cradle's self-tap hole
# --------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..")
cx, cy = stick_l + end_slip, stick_w + joint_clear
ox, oy = cx + 2 * wall, cy + 2 * wall
z_bb = floor_t + under_gap
z_bt = z_bb + stick_board_t
z_top = z_bt + parts_h + 0.6
skirt_d = 1.5                  # skirt depth near the ends


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def make_bay():
    b = box(-ox / 2, ox / 2, -oy / 2, oy / 2, 0, z_top)
    b = b.cut(box(-cx / 2, cx / 2, -cy / 2, cy / 2, floor_t, z_top + 1))
    for sy in (-1, 1):   # edge rails
        y0 = cy / 2 - rail_w if sy > 0 else -cy / 2
        b = b.union(box(-cx / 2, cx / 2, y0, y0 + rail_w, floor_t - 0.01, z_bb))
    for sx in (-1, 1):   # cable windows: whole end wall above the board top - 0.6
        x0 = cx / 2 - 0.5 if sx > 0 else -ox / 2 - 1
        b = b.cut(box(x0, x0 + wall + 1.5, -cy / 2, cy / 2, z_bt - 0.6, z_top + 1))
    for sx in (-1, 1):   # end ears, full bay width, flat on the bed, below the cable windows (z_bt - 0.6)
        x0, x1 = (ox / 2 - 0.01, ear_x + ear_end) if sx > 0 else (-ear_x - ear_end, -ox / 2 + 0.01)
        b = b.union(box(x0, x1, -oy / 2, oy / 2, 0, ear_t))
        b = b.cut(cq.Workplane("XY").center(sx * ear_x, 0).circle(m3 / 2).extrude(ear_t + 2).translate((0, 0, -1)))
        # 0.4 x 45 deg mouth on the bed face (it sits on the badge): elephant foot stays out of the hole
        b = b.cut(cq.Workplane("XY", origin=(0, 0, -0.01)).center(sx * ear_x, 0)
                  .circle(m3 / 2 + 0.41).workplane(offset=0.42).circle(m3 / 2 - 0.01).loft())
    return b


def make_cover():
    plate = box(-ox / 2, ox / 2, -oy / 2, oy / 2, z_top, z_top + lid_t)
    hy = (cy - lid_fit) / 2
    hx = (cx - lid_fit) / 2
    c = plate
    for sy in (-1, 1):
        y0 = hy - skirt_t if sy > 0 else -hy
        c = c.union(box(-hx, hx, y0, y0 + skirt_t, z_top - skirt_d, z_top + 0.01))           # press-fit skirt
        c = c.union(box(-hx + conn_clear, hx - conn_clear, y0, y0 + skirt_t, z_bt - clamp, z_top + 0.01))  # clamp
    return c


def on_badge(w):
    """bay frame -> badge frame (cradle_v2): floor on the tab's front face, bay X along the badge, open side forward"""
    return w.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, badge_tab_y, badge_hole_z))


def screws_on_badge():
    """the two M3 x 14 (head 5.5 x 3) in the badge frame: head on the ear, shank through the tab into the cradle"""
    out = []
    for sx in (-1, 1):
        y_head = badge_tab_y - ear_t
        s = cq.Workplane("XZ", origin=(0, y_head, 0)).center(sx * ear_x, badge_hole_z).circle(2.75).extrude(3.0)
        s = s.union(cq.Workplane("XZ", origin=(0, y_head, 0)).center(sx * ear_x, badge_hole_z).circle(1.5).extrude(-screw_len))
        out.append(s)
    return out


def board():
    return box(-stick_l / 2, stick_l / 2, -stick_w / 2, stick_w / 2, z_bb, z_bt)


def cutter():
    h = joint_clear / 2
    return box(-ox / 2 - h, ox / 2 + h, -oy / 2 - h, oy / 2 + h, -h, z_top + lid_t + h)


def to_bed(w):
    return w.translate((0, 0, -w.val().BoundingBox().zmin))


def vol(w):
    try:
        return w.val().Volume()
    except Exception:
        return 0.0


def main():
    bay, cov, brd = make_bay(), make_cover(), board()
    print("bay %.1f x %.1f x %.1f mm (ears to +-%.1f, holes %.0f apart) + cover %.1f" % (ox, oy, z_top, ear_x + ear_end, 2 * ear_x, lid_t))
    print("bay/board overlap %.3f mm3 (want 0)" % vol(bay.intersect(brd)))
    print("cover/bay overlap %.3f mm3" % vol(cov.intersect(bay)))
    print("cover/board overlap %.3f mm3 (edge clamp)" % vol(cov.intersect(brd)))
    for n, w in (("stick_bay", to_bed(bay)),
                 ("stick_bay_cover", to_bed(cov.rotate((0, 0, 0), (1, 0, 0), 180)))):
        cq.exporters.export(w, os.path.join(OUT, "stl", n + ".stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(w, os.path.join(OUT, "step", n + ".step"))
    cq.exporters.export(cutter(), os.path.join(OUT, "step", "stick_bay_cutter.step"))


if __name__ == "__main__":
    main()
