# capkit under real MicroPython (unix port): micropython tests/mpy_capkit.py <lib dir> <apps dir>
import sys
sys.path.insert(0, sys.argv[1])
import capkit


class Clock:
    t = 0

    def ticks_ms(self):
        return self.t

    def ticks_diff(self, a, b):
        return a - b

    def ticks_add(self, a, b):
        return a + b


class Bd:
    ticks = 0
    ticks_delta = 16

    def pressed(self, b=None):
        return [] if b is None else False

    def held(self, b=None):
        return [] if b is None else False

    def released(self, b=None):
        return [] if b is None else False

    def battery_level(self):
        return 50

    extra = 7


class Link:
    last = None
    nxt = None

    def poll(self, now):
        r = self.nxt
        self.nxt = None
        if r is not None:
            self.last = r
        return r

    def recenter(self):
        pass


def rep(held=0, pressed=0, x=0, y=0):
    return {"held": held, "pressed": pressed, "x": int(x * 32767 / 30), "y": int(y * 32767 / 30),
            "xy_valid": True, "relative": False}


clk = Clock()
capkit.time = clk
capkit.load_user = lambda: {"enabled": True, "head": True, "on_deg": 12, "invert_x": False,
                            "invert_y": False, "repeat_ms": 300, "home_s": 2}
bd = Bd()
link = Link()
kit = capkit.install(None, real=bd, link=link)


def frame(r):
    clk.t += 50
    bd.ticks = clk.t
    link.nxt = r
    return kit.pressed("BUTTON_B")


frame(rep())
assert frame(rep(held=1, pressed=1))
assert kit.held("BUTTON_B") and kit.held() == ["BUTTON_B"]
frame(rep())
assert kit.released("BUTTON_B")
frame(rep(x=20))
assert kit.pressed("BUTTON_C") and kit.pressed() == ["BUTTON_C"]
assert kit.ticks == bd.ticks and kit.ticks_delta == 16 and kit.battery_level() == 50
assert kit.extra == 7                 # __getattr__ pass-through
print("capkit OK under MicroPython")


# pad + stick, with the real driver over a fake TCA9555 and the real tilt maths
import qwstpad_badge as qp
import stick_tilt


class Bus:
    def __init__(self):
        self.regs = {}
        self.down = set()

    def writeto_mem(self, a, reg, data):
        if a != 0x21:
            raise OSError(19)
        self.regs[reg] = data[0] | (data[1] << 8)

    def readfrom_mem(self, a, reg, n):
        if a != 0x21:
            raise OSError(19)
        v = 0
        for name in self.down:
            v |= 1 << qp.BITS[name]
        return bytes((v & 0xFF, v >> 8))


class Stick:
    g = (0.0, 0.0, 1.0)

    def accel(self):
        return self.g


bus = Bus()
pad = qp.Pad(bus, clock=clk)
stick = Stick()
capkit._kit = None
capkit.load_zero = lambda: None
capkit.save_zero = lambda g0: None
link2 = Link()
kit = capkit.install(None, real=bd, link=link2, pad=pad, stick=stick)


def pframe():
    clk.t += 50
    bd.ticks = clk.t
    return kit.pressed("BUTTON_B")


pframe()
pframe()
bus.down = {"X"}
pframe()
assert kit.pressed("BUTTON_UP") and kit.held("BUTTON_UP"), "pad X = up"
bus.down = {"+"}
assert pframe() and not kit.held("BUTTON_UP")
bus.down = set()
pframe()
stick.g = (0.0, -0.34, 0.94)          # about 20 deg right
pframe()
assert kit.held("BUTTON_C"), kit.head_deg()
r, p = stick_tilt.angles((1.0, 0.0, 0.0), (0.94, 0.0, -0.34))
assert -1 < r < 1 and -21 < p < -19, p     # toward +Z from the bay pose = nod up
print("capkit pad + stick OK under MicroPython")

# every generated app must at least compile under MicroPython
import os
root = sys.argv[2]
n = 0
for app in sorted(os.listdir(root)):
    for f in os.listdir(root + "/" + app):
        if f.endswith(".py"):
            p = root + "/" + app + "/" + f
            with open(p) as fh:
                # the unix build has no native emitter; the badge does
                compile(fh.read().replace("@micropython.native", ""), p, "exec")
            n += 1
for lib in ("capkit.py", "qwstpad_badge.py", "stick_tilt.py"):
    with open(sys.argv[1] + "/" + lib) as fh:
        compile(fh.read(), lib, "exec")
print("compiled", n, "app files + capkit, qwstpad_badge, stick_tilt")
