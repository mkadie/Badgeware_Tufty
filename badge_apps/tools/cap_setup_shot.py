"""
Screenshot of Cap Setup for the guides, on a PC: the Bunny Feeding Frenzy badge_sim's fake
Badgeware (stand-in font), capkit with a fake Qw/ST Pad and Multi-Sensor Stick, then with a fake cap.

    python3 tools/cap_setup_shot.py <out dir>     # cap_setup_pad.png, cap_setup_cap.png (x3)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "bunnyfeedingfrenzy", "tools"))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import builtins  # noqa: E402

import badge_sim as sim  # noqa: E402
from PIL import ImageDraw, Image  # noqa: E402


class _Shape:
    def __init__(self, kind, *a):
        self.kind, self.a = kind, a


class shape:
    @staticmethod
    def circle(x, y, r):
        return _Shape("circle", x, y, r)

    @staticmethod
    def rounded_rectangle(x, y, w, h, r):
        return _Shape("rrect", x, y, w, h, r)


def _draw_shape(self, s):
    layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if s.kind == "circle":
        x, y, r = s.a
        d.ellipse([x - r, y - r, x + r, y + r], fill=self.pen.rgba)
    else:
        x, y, w, h, r = s.a
        d.rounded_rectangle([x, y, x + w - 1, y + h - 1], r, fill=self.pen.rgba)
    self._paste(layer)


def main(out):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    bd = sim.install()
    bd.ticks = 0
    builtins.screen = sim.image(160, 120)           # Cap Setup runs in LORES
    builtins.shape = shape
    sim.image.shape = _draw_shape
    sim.font.ark = sim._Font("ark", 10)
    import capkit
    from test_capkit import FakeLink, rep
    from test_capkit_pad import FakePad, FakeStick
    capkit.load_user = lambda: {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS}
    capkit.save_user = lambda u: None
    capkit.load_zero = lambda: None
    capkit.save_zero = lambda g0: None
    pad, stick = FakePad(), FakeStick()
    link = FakeLink()
    capkit.install(None, real=bd, link=link, pad=pad, stick=stick)
    app = os.path.join(ROOT, "apps", "cap_setup")
    src = open(os.path.join(app, "__init__.py")).read().replace(
        'APP_DIR = "/system/apps/cap_setup"', "APP_DIR = %r" % app)
    g = {"__name__": "cap_setup", "run": lambda fn: None}   # the firmware's loop: we drive update()
    exec(compile(src, "cap_setup", "exec"), g)

    def frame(down=(), roll=0.0, pitch=0.0, report=None):
        link.next = report
        pad.down = set(down)
        stick.tilt(roll, pitch)
        sim._Clock.ms += 50
        bd.ticks = sim._Clock.ms
        g["update"]()
        bd.update()

    for _ in range(4):
        frame()                                     # rest pose = zero
    g["sel"] = 7                                    # the "Pad" line
    for _ in range(3):
        frame(down={"R", "+"}, roll=10, pitch=-6)   # head a little right and up
    im = builtins.screen.im.convert("RGB")
    im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    im.save(os.path.join(out, "cap_setup_pad.png"))
    print("wrote cap_setup_pad.png")

    # the cap instead: plugged in, head turned left and down a little, a sip held
    pad.present = False
    g["sel"] = 0
    for _ in range(3):
        frame(report=rep(held=1, x=-0.35, y=0.2))
    im = builtins.screen.im.convert("RGB")
    im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    im.save(os.path.join(out, "cap_setup_cap.png"))
    print("wrote cap_setup_cap.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
