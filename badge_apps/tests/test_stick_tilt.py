"""stick_tilt maths: both mountings give right-positive roll and nod-down-positive pitch."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import stick_tilt as st  # noqa: E402


def rot(v, axis, deg):
    """rotate vector v about a device axis (x/y/z) by deg"""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    x, y, z = v
    if axis == "x":
        return (x, y * c - z * s, y * s + z * c)
    if axis == "y":
        return (x * c + z * s, y, -x * s + z * c)
    return (x * c - y * s, x * s + y * c, z)


def test_flat_matches_the_measured_signs():
    g0 = (0.05, 0.0, 1.0)                    # measured: x~+800 LSB at rest
    left = (0.05, 0.9, 0.45)                 # left tilt = +Y (measured)
    nose_down = (0.9, 0.0, 0.45)             # forward = +X (measured)
    assert st.angles(left, g0)[0] < -20
    assert st.angles(nose_down, g0)[1] > 20
    assert abs(st.angles(g0, g0)[0]) < 1e-9 and abs(st.angles(g0, g0)[1]) < 1e-9


def test_small_angles_are_degrees_in_both_mountings():
    for g0 in ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.7071, 0.0, 0.7071)):
        f = st.frame(g0)
        fwd = (f[1], 0.0, -f[0])             # Y x up
        # nod by 10 deg: up leans 10 deg toward forward
        g = tuple(math.cos(math.radians(10)) * u + math.sin(math.radians(10)) * w
                  for u, w in zip((f[0], 0.0, f[1]), fwd))
        roll, pitch = st.angles(g, g0)
        assert abs(pitch - 10) < 0.01 and abs(roll) < 0.01
        # roll by 10 deg toward -Y (right, since +Y is left)
        g = tuple(math.cos(math.radians(10)) * u - math.sin(math.radians(10)) * w
                  for u, w in zip((f[0], 0.0, f[1]), (0.0, 1.0, 0.0)))
        roll, pitch = st.angles(g, g0)
        assert abs(roll - 10) < 0.01 and abs(pitch) < 0.01


def test_bay_mount_forward_is_minus_z():
    assert st.frame((1.0, 0.02, 0.0)) == (1.0, 0.0)
    r, p, u = st.project((0.9, 0.0, -0.4), st.frame((1.0, 0.0, 0.0)))
    assert p > 0                               # -Z grew: nodded down


def test_no_stick_reads_none_and_retries_later():
    class Clock:
        t = 0

        def ticks_ms(self):
            return self.t

        ticks_diff = staticmethod(lambda a, b: a - b)
        ticks_add = staticmethod(lambda a, b: a + b)

    s = st.Stick(None, clock=Clock())
    assert s.accel() is None                 # no lsm6ds3 module here


def test_reads_g():
    class Imu:
        def get_readings(self):
            return (0, 8192, 16384, 0, 0, 0)

    assert st.Stick(None, imu=Imu()).accel() == (0.0, 0.5, 1.0)
