"""Fit checks for the boom: pitch range against the base, tilt range against the yoke, default reach."""
import numpy as np
import cap_hud_mount as m
import cradle_v2 as c2
import boom as b
import stick_bay as sb

def stick_local(r, L):
    return b.make_stick(L).translate((0, r, b.stick_w_root - b.stick_a / 2))

def main():
    badge = c2.load_badge()
    cradle = c2.make_cradle(badge)[0]
    assert (sb.ear_x, sb.badge_hole_z) == (c2.tab_hole_x, c2.tab_hole_z), "stick bay ears must match the badge screw holes"
    bay = sb.on_badge(sb.make_bay()).union(sb.on_badge(sb.make_cover()))
    print("stick bay on the badge: bay/badge %.3f bay/cradle %.3f (want 0)" % (m.inter(bay, badge), m.inter(bay, cradle)))
    for s in sb.screws_on_badge():
        print("  M3 x %.0f badge screw: /cradle %.2f (thread ribs only) /badge %.2f /bay %.2f" % (
            sb.screw_len, m.inter(s, cradle), m.inter(s, badge), m.inter(s, bay)))
        bay = bay.union(s)
    base, back, root, yoke, cpl = b.make_base(), b.make_backing(), b.make_root(), b.make_yoke(), b.make_coupler()
    print("pitch range (root, rear stick at -45) vs base:")
    for p in (-15, -10, 0, 10, 20, 30, 40, 50):
        rt = b.boom_tf(root, p)
        st = b.boom_tf(stick_local(b.rear_min, b.stick_len), p)
        print("  pitch %3d: root/base %.2f  stick/base %.2f  root/backing %.2f" % (p, m.inter(rt, base), m.inter(st, base), m.inter(rt, back)))
    pitch, uy, tilt, D, ang = b.solve(b.target_d)
    print("default: pitch %.1f hinge %.1f tilt %.1f D %.0f down %.1f" % (pitch, uy, tilt, D, ang))
    r = b.rear_min
    joint = r + b.stick_len
    yk_ = b.yoke_place(yoke, uy, pitch)
    sticks = b.boom_tf(stick_local(r, b.stick_len).union(stick_local(joint, b.ext_len)), pitch)
    cp = b.boom_tf(cpl.translate((0, joint, b.stick_w_root)), pitch)
    print("stick front end %.0f, joint %.0f, coupler %.0f..%.0f, yoke block %.0f..%.0f" % (
        joint + b.ext_len, joint, joint - 25, joint + 25, uy - 25, uy))
    print("yoke/stick %.3f (should be 0)  coupler/stick %.3f  root/stick %.3f" % (
        m.inter(yk_, sticks), m.inter(cp, sticks), m.inter(b.boom_tf(root, pitch), sticks)))
    print("relative tilt range vs yoke and sticks:")
    for t in (-40, -30, -20, -10, 0, 10, 20, 30, 45, 60, 75):
        cr = b.cradle_place(cradle, uy, pitch, t)
        bd = b.cradle_place(badge, uy, pitch, t)
        by = b.cradle_place(bay, uy, pitch, t)
        print("  tilt %4d: cradle/yoke %.2f badge/yoke %.2f cradle/stick %.2f badge/stick %.2f bay/yoke %.2f bay/stick %.2f" % (
            t, m.inter(cr, yk_), m.inter(bd, yk_), m.inter(cr, sticks), m.inter(bd, sticks), m.inter(by, yk_), m.inter(by, sticks)))
    # reach per combination
    for name, segs in (("220 only", [220]), ("220+150", [220, 150]), ("220+220", [220, 220])):
        L = sum(segs)
        front_max = b.rear_min + L
        lo = (b.rear_min + segs[0] + 25 + 25) if len(segs) > 1 else (b.root_half + 25 + 2)
        # yoke hinge range
        for uyv in (lo, front_max):
            # distance at this hinge, pitch chosen for 12 deg down
            best = None
            for p in np.arange(-10, 45, 0.25):
                d, a = b.view(uyv, p, p - b.gaze_down)
                if best is None or abs(a - b.gaze_down) < best[0]:
                    best = (abs(a - b.gaze_down), p, d)
            print("  %-9s hinge %5.0f -> pitch %5.1f, eye-to-screen %4.0f mm" % (name, uyv, best[1], best[2]))

if __name__ == "__main__":
    main()
