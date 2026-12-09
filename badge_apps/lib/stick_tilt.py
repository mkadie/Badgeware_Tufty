"""Head tilt from Pimoroni's Multi-Sensor Stick (LSM6DS3 at 0x6A), for capkit and Bunny Feeding Frenzy.

Measured on the badge 2026-12-03 with the stick flat on the brim: +-2 g at ~16400 LSB/g,
device Y = roll (left tilt = +Y), device X = pitch (nose down = +X), Z up.

The stick can also stand in the stick bay on the badge's top strip, face toward the eye.
Both mountings keep the stick's Y axis left-right, so the maths does not assume which way
is up: the rest reading (g0) gives "up" (g0 without its Y part), and forward is Y x up.
Flat, that is X as before; standing in the bay (up = +X), forward is -Z.  The signs for
the bay are derived, NOT yet measured; Flip L/R and Flip U/D fix them if they are wrong.

    roll  > 0 = head tilted right    pitch > 0 = head nodded down (degrees, from the rest pose)
"""

import math
import time

LSB_PER_G = 16384.0
RETRY_MS = 2000


class Stick:
    """The accelerometer, (x, y, z) in g; None while no stick answers (retried every 2 s)."""

    def __init__(self, i2c, clock=time, imu=None):
        self.i2c = i2c
        self.clock = clock
        self.imu = imu
        self.errors = 0
        self._next_try = 0

    def accel(self):
        if self.imu is None:
            now = self.clock.ticks_ms()
            if self.clock.ticks_diff(now, self._next_try) < 0:
                return None
            try:
                from lsm6ds3 import LSM6DS3, NORMAL_MODE_104HZ
                self.imu = LSM6DS3(self.i2c, mode=NORMAL_MODE_104HZ)
            except Exception:        # noqa: BLE001 -- no stick (or no driver off the badge)
                self._next_try = self.clock.ticks_add(now, RETRY_MS)
                return None
        try:
            ax, ay, az = self.imu.get_readings()[:3]
        except OSError:
            self.errors += 1
            return None
        return (ax / LSB_PER_G, ay / LSB_PER_G, az / LSB_PER_G)


def frame(g0):
    """(ux, uz): the unit 'up' in the stick's X-Z plane, from the rest reading g0."""
    ux, uz = g0[0], g0[2]
    n = math.sqrt(ux * ux + uz * uz)
    if n < 0.2:                      # stick standing on its end: fall back to flat
        return (0.0, 1.0)
    return (ux / n, uz / n)


def project(g, f):
    """(roll, forward, up) parts of reading g in the frame f; roll already signed right-positive."""
    ux, uz = f
    return (-g[1], g[0] * uz - g[2] * ux, g[0] * ux + g[2] * uz)


def angles(g, g0, f=None):
    """(roll, pitch) in degrees of reading g from the rest reading g0."""
    if f is None:
        f = frame(g0)
    r, p, u = project(g, f)
    r0, p0, u0 = project(g0, f)
    d = math.degrees
    return (d(math.atan2(r, u)) - d(math.atan2(r0, u0)), d(math.atan2(p, u)) - d(math.atan2(p0, u0)))
