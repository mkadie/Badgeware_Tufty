"""Stick bay: a closed holder for the Pimoroni Multi-Sensor Stick (the kit's
IMU board) with a press-fit cover and a Qw/ST cable window at each end, so a
lead can go in one end and out the other.

The stick sits snug between the side walls on two edge rails. The cover's two
side skirts press into the bay and bear on the board's long edges over the
middle, clear of the Qw/ST connectors at the ends.

Print: bay floor down, cover top face down. No supports. Metric.
Mount: VHB tape under the flat floor, or 2 x M3 through the ears.
Slot option: step/stick_bay_cutter.step is the bay outline + joint_clear/2;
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
ear, m3 = 6.0, 3.4             # mounting ear beyond the wall, M3 clearance hole
ear_x = 15.0                   # ears at x = +-ear_x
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
    for sy in (-1, 1):   # ears
        y0 = oy / 2 - 0.01 if sy > 0 else -oy / 2 - ear
        yc = sy * (oy / 2 + ear / 2)
        for x in (-ear_x, ear_x):
            e = box(x - 5, x + 5, y0, y0 + ear + 0.01, 0, floor_t)
            e = e.cut(cq.Workplane("XY").center(x, yc).circle(m3 / 2).extrude(10).translate((0, 0, -1)))
            b = b.union(e)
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
    print("bay %.1f x %.1f (ears %.1f) x %.1f mm + cover %.1f" % (ox, oy, oy + 2 * ear, z_top, lid_t))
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
