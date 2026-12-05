# Run Cap Setup and the patched launcher for a few hundred frames under MicroPython
# with no-op drawing stand-ins and a scripted fake cap.  Catches name errors, bad
# calls into capkit, and the launcher patch not finding its apps.
#   micropython tests/mpy_smoke_apps.py <badge_apps dir> <stock backup dir>
import sys
import os
import builtins

ROOT = sys.argv[1]
STOCK = sys.argv[2]
sys.path.insert(0, ROOT + "/lib")
import capkit


class Any:
    width = 24
    height = 24
    x = 0
    y = 0

    def __init__(self, *a, **k):
        pass

    def __call__(self, *a, **k):
        return Any()

    def __getattr__(self, n):
        return Any()

    def measure_text(self, s, *a):
        return (len(s) * 5, 8)

    def spritesheet(self, *a):
        return Any()


class Screen(Any):
    width = 160
    height = 120


calls = {"text": []}


class Scr(Screen):
    def text(self, s, x, y, *a):
        calls["text"].append(s)


for n in ("color", "shape", "brush", "font", "mat3", "image", "display", "rect"):
    setattr(builtins, n, Any())
builtins.screen = Scr()


class vec2:
    def __init__(self, x, y):
        self.x, self.y = x, y


builtins.vec2 = vec2
# real pins are objects, not the "BUTTON_X" strings capkit falls back to
for i, n in enumerate(("A", "B", "C", "UP", "DOWN", "HOME")):
    setattr(builtins, "BUTTON_" + n, 100 + i)
builtins.HIRES, builtins.LORES, builtins.VSYNC = 1, 2, 4


class Bd:
    ticks = 0
    ticks_delta = 16

    def pressed(self, b=None):
        return [] if b is None else False

    def held(self, b=None):
        return [] if b is None else False

    def released(self, b=None):
        return [] if b is None else False

    def is_charging(self):
        return False

    def battery_level(self):
        return 80

    def mode(self, *a):
        pass


bd = Bd()
builtins.badge = bd


class Clock:
    t = 0

    def ticks_ms(self):
        return self.t

    def ticks_diff(self, a, b):
        return a - b

    def ticks_add(self, a, b):
        return a + b


clk = Clock()
capkit.time = clk
saved = {}
capkit.load_user = lambda: dict(saved) if saved else {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS}
capkit.save_user = lambda s: saved.update(s) or True


class Link:
    last = None
    script = []

    def poll(self, now):
        r = self.script.pop(0) if self.script else self.last
        self.last = r
        return r

    def recenter(self):
        print("  recentre sent")


def rep(held=0, pressed=0, x=0, y=0):
    return {"held": held, "pressed": pressed, "x": int(x * 32767 / 30), "y": int(y * 32767 / 30),
            "xy_valid": True, "relative": False}


link = Link()
# as on the badge: install() must find the firmware's badge itself (builtins override dict)
kit = capkit.install(None, link=link)
assert kit._real is bd, kit._real
assert kit._b["B"] == BUTTON_B and kit._b["UP"] == BUTTON_UP, kit._b

# the stand-in filesystem helpers the launcher uses
def file_exists(p):
    try:
        os.stat(p)
        return True
    except OSError:
        return False


def is_dir(p):
    try:
        return os.stat(p)[0] & 0x4000 != 0
    except OSError:
        return False


builtins.file_exists = file_exists
builtins.is_dir = is_dir

result = {}


def make_run(frames, name):
    def run(update):
        out = None
        for i in range(frames):
            clk.t += 40
            bd.ticks = clk.t
            out = update()
            if out is not None:
                break
        result[name] = out
        return Any()
    return run


# --- Cap Setup: walk down to "Turn", raise it twice, then recentre
link.script = [rep()] + [rep(y=20), rep()] * 2 + [rep(x=20), rep(), rep(x=20), rep()] + \
              [rep(y=20), rep()] * 5 + [rep(pressed=1), rep()]
builtins.run = make_run(60, "cap_setup")
sys.path.insert(0, ROOT + "/apps/cap_setup")
# the unix port has no os.chdir: drop the apps' chdir lines
exec(open(ROOT + "/apps/cap_setup/__init__.py").read().replace("os.chdir(APP_DIR)", "pass"), {"__name__": "cap_setup"})
print("cap_setup ran; saved settings:", saved)
assert saved.get("on_deg") == 18, saved
assert "Cap Setup" in calls["text"] and "cap connected" in calls["text"]

# --- the launcher over a staged /system/apps: stock apps + the cap ones
stage = "/tmp/capkit_smoke_apps"
os.system("rm -rf %s && mkdir -p %s && cp -r %s/apps/. %s/ && cp -r %s/apps/. %s/" %
          (stage, stage, STOCK, stage, ROOT, stage))
src = open(ROOT + "/apps/menu/__init__.py").read().replace("/system/apps", stage).replace("os.chdir(", "len(")
app_py = open(ROOT + "/apps/menu/app.py").read()
sys.path.insert(0, stage + "/menu")
for m in ("ui", "app"):
    sys.modules.pop(m, None)
capkit.load_user = lambda: {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS}
# head right twice, then sip: launch the third app
link.script = [rep()] * 2 + [rep(x=20), rep(), rep(x=20), rep(), rep(pressed=1)]
builtins.run = make_run(40, "menu")
g = {"__name__": "menu"}
exec(src, g)
apps = g["apps"]
marked = [a.name for a in apps.apps if a.cap]
print("menu: %d apps, %d with a plus" % (len(apps.apps), len(marked)))
print("  plus:", ", ".join(marked))
print("  no plus:", ", ".join(a.name for a in apps.apps if not a.cap))
print("  sip launched:", g["on_exit"] if "on_exit" in g else result["menu"])
assert result["menu"] == apps.apps[2].path, result["menu"]
print("smoke OK")
