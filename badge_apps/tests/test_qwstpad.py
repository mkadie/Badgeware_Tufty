"""qwstpad_badge without hardware: a fake TCA9555 on a fake bus."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import qwstpad_badge as qp  # noqa: E402


class Clock:
    def __init__(self):
        self.t = 0

    def ticks_ms(self):
        return self.t

    @staticmethod
    def ticks_diff(a, b):
        return a - b

    @staticmethod
    def ticks_add(a, b):
        return a + b


class Bus:
    """One TCA9555 at `addr`; `down` = button names held (already inverted, as the polarity register does)."""

    def __init__(self, addr=0x21):
        self.addr = addr
        self.regs = {}
        self.down = set()
        self.fail = False
        self.tries = []

    def writeto_mem(self, a, reg, data):
        self.tries.append(a)
        if a != self.addr or self.fail:
            raise OSError(19)
        self.regs[reg] = data[0] | (data[1] << 8)

    def readfrom_mem(self, a, reg, n):
        if a != self.addr or self.fail:
            raise OSError(19)
        v = self.regs.get(qp._OUT0, 0) & ~qp._MASK      # LED pins read back their output
        for name in self.down:
            v |= 1 << qp.BITS[name]
        return bytes((v & 0xFF, v >> 8))


def test_finds_pad_sets_it_up_and_reads():
    bus, clk = Bus(0x25), Clock()
    pad = qp.Pad(bus, clock=clk)
    bus.down = {"+", "X"}
    assert pad.poll() == {"+", "X"}
    assert pad.addr == 0x25 and pad.alive
    assert 0x23 not in bus.tries                     # the stick's light sensor is never written
    assert bus.regs[qp._CFG0] == qp._CFG and bus.regs[qp._POL0] == qp._POL
    out = bus.regs[qp._OUT0]
    assert not out & (1 << qp.LED_BITS[0])           # LED 1 on (active low)
    assert all(out & (1 << b) for b in qp.LED_BITS[1:])


def test_every_button_maps_to_one_bit_and_led_pins_are_ignored():
    bus, clk = Bus(), Clock()
    pad = qp.Pad(bus, clock=clk)
    for n in qp.NAMES:
        bus.down = {n}
        assert pad.poll() == {n}
    assert len(set(qp.BITS.values())) == 10
    assert not set(qp.BITS.values()) & set(qp.LED_BITS)
    assert set(qp.DIRS) == set(qp.NAMES) - {"+", "-"}


def test_absent_pad_retries_once_a_second():
    bus, clk = Bus(0x40), Clock()
    pad = qp.Pad(bus, clock=clk)
    assert pad.poll() is None
    n = len(bus.tries)
    assert n == 3                                    # 0x21, 0x25, 0x27
    clk.t = 500
    assert pad.poll() is None and len(bus.tries) == n
    clk.t = 1000
    pad.poll()
    assert len(bus.tries) == 2 * n


def test_missed_reads_keep_state_until_lost():
    bus, clk = Bus(), Clock()
    pad = qp.Pad(bus, clock=clk)
    bus.down = {"U"}
    pad.poll()
    bus.fail = True
    for _ in range(qp.LOST_AFTER - 1):
        assert pad.poll() == {"U"}
    assert pad.poll() is None and not pad.alive
    bus.fail = False
    clk.t = qp.RETRY_MS
    assert pad.poll() == {"U"}
