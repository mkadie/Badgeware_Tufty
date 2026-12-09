"""M3 self-tapping holes, the same cavity as the Chordasaurus case (chord_braille mech/case, v7b).

M3ThreadCutter.step is T-Rex's thread-cutter body: a 3.2 mm bore with three 0.75 mm lobes, leaving three
ribs at 2.6 mm for the screw to cut, and a 1.5 mm lead-in where the screw enters. The screw cuts its own
thread on first insertion: no nuts, no heat-set inserts, no pilot drilling. The case uses 7.3 mm deep
cavities with 7.0 mm of thread.

Credit: the self-tapping hole follows Thomas Sanladerer's work (Made with Layers,
https://www.youtube.com/@MadeWithLayers).

self_tap(...)    cavity along Z
self_tap_x(...)  cavity along X
For a hole that lies horizontal in print, pass `up` (the print-up direction): a lobe, not a rib, then faces
up and a 45 deg teardrop roof is added over it, as for any horizontal hole.
"""
import os, math
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
# The cutter body is T-Rex's own file from the Chordasaurus repo (chord_braille mech/case/M3ThreadCutter.step).
# It is not committed here: copy it next to this script, or point SELF_TAP_STEP at it.
SELF_TAP_STEP = os.environ.get("SELF_TAP_STEP", os.path.join(HERE, "M3ThreadCutter.step"))
CUTTER_LEN = 15.0
SELF_TAP_LEN = 7.3        # blind cavity depth used in the Chordasaurus panel bosses
R = 1.6                   # bore radius (3.2)
_cutter = None


def _base():
    global _cutter
    if _cutter is None:
        if not os.path.exists(SELF_TAP_STEP):
            raise FileNotFoundError("M3ThreadCutter.step not found at %s: copy it from chord_braille "
                                    "mech/case/ or set SELF_TAP_STEP" % SELF_TAP_STEP)
        c = cq.importers.importStep(SELF_TAP_STEP)
        b = c.val().BoundingBox()
        c = c.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmax))   # lead-in end to z = 0
        _cutter = c.rotate((0, 0, 0), (1, 0, 0), 180)        # runs up from z = 0; ribs at 30/150/270 deg, lobe on +Y
    return _cutter


def _along_z(L, up=None):
    """cavity from z = 0 (lead-in) to z = L; `up` = (ux, uy) in XY or None"""
    assert L <= CUTTER_LEN, "cutter is 15 mm long"
    c = _base().translate((0, 0, -0.01)).intersect(
        cq.Workplane("XY").box(10, 10, L + 0.03, centered=(True, True, False)).translate((0, 0, -0.02)))
    if up is not None:
        # horizontal in print: the two upper ribs (centred 30 and 150 deg, flat at r 1.3) end in a near-radial
        # step on their lower side, a 0.15 mm ledge facing down. Fill under each from where the rib's own face reaches 43 deg down to
        # the bore at 42 deg from vertical so the hole prints without that ledge (the screw cuts a little more).
        k = 1.1                                    # slope of the fill face (dy/dx), steeper than 45 deg
        for sx in (-1, 1):
            cx, cy = sx * 1.328 * math.cos(math.radians(23)), 1.328 * math.sin(math.radians(23))   # on the rib, 7 deg below its centre, where it reaches 43 deg
            # where the fill face meets the 1.6 circle: (cx + sx t, cy - k t)
            a, b, cc = 1 + k * k, 2 * (cx * sx - cy * k), cx * cx + cy * cy - R * R
            t = (-b + math.sqrt(b * b - 4 * a * cc)) / (2 * a)
            bx, by = cx + sx * t, cy - k * t
            wedge = [(cx, cy), (bx, by), (sx * 2.6, by), (sx * 2.6 * math.cos(math.radians(23)), 2.6 * math.sin(math.radians(23)))]
            c = c.cut(cq.Workplane("XY", origin=(0, 0, -0.05)).polyline(wedge).close().extrude(L + 0.1))
        ux, uy = up
        c = c.rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(uy, ux)) - 90)
        px, py = -uy, ux
        tri = [(R * 0.7071 * (px + ux), R * 0.7071 * (py + uy)), (R * 1.4142 * ux, R * 1.4142 * uy),
               (R * 0.7071 * (-px + ux), R * 0.7071 * (-py + uy))]
        c = c.union(cq.Workplane("XY", origin=(0, 0, -0.01)).polyline(tri).close().extrude(L + 0.02))
    return c


def self_tap(x, y, z_lead, z_end, up=None):
    """cavity along Z: lead-in at z_lead (where the screw enters), running to z_end (either way)"""
    c = _along_z(abs(z_end - z_lead), up)
    if z_end < z_lead:
        ax = (1, 0, 0) if up is None else (up[0], up[1], 0)
        c = c.rotate((0, 0, 0), ax, 180)                   # flip about the up axis: keeps the lobe up
    return c.translate((x, y, z_lead))


def self_tap_x(y, z, x_lead, x_end, up=None):
    """cavity along X: lead-in at x_lead, running to x_end; `up` = (uy, uz) in YZ or None"""
    upz = None if up is None else (-up[1], up[0])          # rotating +90 about Y sends (a, b, 0) to (0, b, -a)
    c = _along_z(abs(x_end - x_lead), upz).rotate((0, 0, 0), (0, 1, 0), 90)   # now runs +X from x = 0
    if x_end < x_lead:
        ax = (0, 0, 1) if up is None else (0, up[0], up[1])
        c = c.rotate((0, 0, 0), ax, 180)
    return c.translate((x_lead, y, z))


def counterbore_x(y, z, x_face, depth, d=6.4, up=None):
    """counterbore along X into a face at x_face (depth > 0 goes +X), teardrop roof toward `up` in YZ"""
    r = d / 2
    x0, x1 = sorted((x_face - math.copysign(0.5, depth), x_face + depth))
    c = cq.Workplane("YZ", origin=(x0, 0, 0)).center(y, z).circle(r).extrude(x1 - x0)
    if up is not None:
        uy, uz = up
        py, pz = -uz, uy
        tri = [(y + r * 0.7071 * (py + uy), z + r * 0.7071 * (pz + uz)), (y + r * 1.4142 * uy, z + r * 1.4142 * uz),
               (y + r * 0.7071 * (-py + uy), z + r * 0.7071 * (-pz + uz))]
        c = c.union(cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(tri).close().extrude(x1 - x0))
    return c
