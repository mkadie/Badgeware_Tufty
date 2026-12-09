"""Pimoroni Qw/ST Pad on the Tufty 2350's Qw/ST port, for capkit and Bunny Feeding Frenzy.

The pad is a TCA9555 16-bit I/O expander: 10 buttons and 4 LEDs.  Pin numbers and
register set-up follow Pimoroni's qwstpad-micropython (MIT, (c) 2024 Pimoroni Ltd,
src/qwstpad.py):

    D-pad   U 1, D 4, L 2, R 3        face    X 15 (top), B 12 (bottom), Y 13 (left), A 14 (right)
    centre  + 11, - 5                 LEDs    6, 7, 9, 10 (active low)

The face buttons are a second direction pad, read by POSITION (X up, B down, Y left,
A right); DIRS gives each button's direction.  The ABXY placement is the usual one for
that layout and is NOT yet checked on a real pad (Cap Setup's live view shows it).

Addresses: 0x21 (default), 0x25, 0x27.  0x23 is skipped: the Multi-Sensor Stick's light
sensor answers there, and a pad cut to 0x23 cannot share the bus with the stick anyway.

Pad.poll(now) returns the set of button names held now, or None while no pad answers.
An absent pad is retried once a second (one NACK per address per second).  A pad
that is there counts as lost only after LOST_AFTER failed reads in a row.  The pad
has no latch: a tap shorter than one poll can be missed, so poll every frame.
"""

import time

__version__ = "1.0"

ADDRS = (0x21, 0x25, 0x27)
BITS = {"U": 1, "L": 2, "R": 3, "D": 4, "-": 5, "+": 11, "B": 12, "Y": 13, "A": 14, "X": 15}
NAMES = tuple(BITS)
DIRS = {"U": "up", "X": "up", "D": "down", "B": "down", "L": "left", "Y": "left", "R": "right", "A": "right"}
LED_BITS = (6, 7, 9, 10)
_IN0, _OUT0, _POL0, _CFG0 = 0x00, 0x02, 0x04, 0x06
# from qwstpad.py: buttons in (1), LEDs out (0); buttons read inverted, so 1 = pressed
_CFG = 0b11111001_00111111
_POL = 0b11111000_00111111
_MASK = 0
for _b in BITS.values():
    _MASK |= 1 << _b
RETRY_MS = 1000
LOST_AFTER = 8


def _u16(v):
    return bytes((v & 0xFF, (v >> 8) & 0xFF))


class Pad:
    def __init__(self, i2c, addr=None, clock=time, led=1):
        self.i2c = i2c
        self.addrs = (addr,) if addr else ADDRS
        self.addr = None             # where the pad answered, None while absent
        self.clock = clock
        self.led = led               # LED to light while connected (1-4), 0 = none
        self.held = None             # names held at the last good read; None while absent
        self.errors = 0
        self._next_try = 0
        self._misses = 0

    @property
    def alive(self):
        return self.held is not None

    def _setup(self, a):
        self.i2c.writeto_mem(a, _CFG0, _u16(_CFG))
        self.i2c.writeto_mem(a, _POL0, _u16(_POL))
        out = 0
        for i, bit in enumerate(LED_BITS):           # active low: 1 = off
            if i + 1 != self.led:
                out |= 1 << bit
        self.i2c.writeto_mem(a, _OUT0, _u16(out))

    def _read(self, a):
        b = self.i2c.readfrom_mem(a, _IN0, 2)
        v = (b[0] | (b[1] << 8)) & _MASK
        return set(n for n, bit in BITS.items() if v & (1 << bit))

    def _find(self):
        for a in self.addrs:
            try:
                self._setup(a)
                got = self._read(a)
            except OSError:
                continue
            self.addr = a
            return got
        return None

    def poll(self, now=None):
        clk = self.clock
        if now is None:
            now = clk.ticks_ms()
        if self.addr is None:
            if clk.ticks_diff(now, self._next_try) < 0:
                return None
            got = self._find()
            if got is None:
                self._next_try = clk.ticks_add(now, RETRY_MS)
                return None
            self._misses = 0
            self.held = got
            return got
        try:
            got = self._read(self.addr)
        except OSError:
            self.errors += 1
            self._misses += 1
            if self._misses < LOST_AFTER:
                return self.held          # a missed read: keep the last state
            self.addr = None
            self.held = None
            self._next_try = clk.ticks_add(now, RETRY_MS)
            return None
        self._misses = 0
        self.held = got
        return got
