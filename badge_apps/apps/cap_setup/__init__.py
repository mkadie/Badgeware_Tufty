# Cap Setup -- settings and a live view for the Sip-N-Puff cap, or the Qw/ST Pad +
# Multi-Sensor Stick (capkit).
#
# UP / DOWN (or tilt the head, or a pad's up/down) pick a line, A / C (or turn the
# head, or a pad's left/right) change it, B (sip / puff / pad +) toggles it or, on
# "Recentre", sets the head's zero pose (holding pad - does that anywhere).
# Settings are saved at once (badgeware State "capkit") and apply to every app
# with a cap.json -- the ones with a plus on the launcher.  The cap, pad and
# stick always work here, even switched off, so you can switch them back on.
# A long puff, or pad + and - held together, leaves, like HOME.
APP_DIR = "/system/apps/cap_setup"

import os
import sys

os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)
if "/system/lib" not in sys.path:
    sys.path.append("/system/lib")

import capkit

badge = capkit.install(APP_DIR, force=True)

BG = color.rgb(15, 30, 45)
INK = color.rgb(230, 240, 255)
DIM = color.rgb(120, 140, 160)
HOT = color.rgb(120, 255, 140)
SEL = color.rgb(40, 80, 120)
WARN = color.rgb(255, 150, 60)

TITLE = font.ark
SMALL = font.sins

user = capkit.load_user()

# (label, key, values, how to show a value)
ITEMS = [
    ("Cap", "enabled", [True, False], lambda v: "ON" if v else "OFF"),
    ("Head", "head", [True, False], lambda v: "ON" if v else "OFF"),
    ("Turn", "on_deg", [6, 9, 12, 15, 18, 24], lambda v: "%d deg" % v),
    ("Flip L/R", "invert_x", [False, True], lambda v: "yes" if v else "no"),
    ("Flip U/D", "invert_y", [False, True], lambda v: "yes" if v else "no"),
    ("Repeat", "repeat_ms", [0, 450, 300, 150], lambda v: {0: "off", 450: "slow", 300: "med", 150: "fast"}.get(v, str(v))),
    ("Exit puff", "home_s", [0, 1, 2, 3, 4], lambda v: "off" if not v else "%d s" % v),
    ("Pad", "pad", [True, False], lambda v: "ON" if v else "OFF"),
    ("Stick tilt", "tilt", [True, False], lambda v: "ON" if v else "OFF"),
    ("Recentre", None, None, lambda v: "sip / +"),
]
ROWS = 8            # lines that fit; the list scrolls past them
sel = 0
note = ""
note_until = 0


def change(step):
    global note, note_until
    label, key, values, _ = ITEMS[sel]
    if key is None:
        badge.recenter()
        note, note_until = "head recentred", badge.ticks + 1500
        return
    cur = user[key]
    i = values.index(cur) if cur in values else 0
    user[key] = values[(i + step) % len(values)]
    if key not in ("enabled", "head", "pad", "tilt"):    # the inputs stay on in here
        badge.cfg[key] = user[key]
    capkit.save_user(user)
    note, note_until = "saved", badge.ticks + 1000


def draw_live(x, y, w):
    # head: a box of +-30 deg with the press threshold marked, the pose as a dot
    screen.pen = SEL
    screen.rectangle(x, y, w, w)
    half = w / 2
    k = half / 30.0
    on = badge.cfg["on_deg"] * k
    screen.pen = DIM
    screen.rectangle(x + half - on, y, 1, w)
    screen.rectangle(x + half + on, y, 1, w)
    screen.rectangle(x, y + half - on, w, 1)
    screen.rectangle(x, y + half + on, w, 1)
    head = badge.head_deg()
    if head is not None:
        hx = max(-30, min(30, head[0])) * k
        hy = max(-30, min(30, head[1])) * k
        screen.pen = HOT
        screen.shape(shape.circle(x + half + hx, y + half + hy, 3))
    # buttons the cap / pad is pressing right now
    names = []
    for n in ("A", "C", "UP", "DOWN", "B"):
        if badge.held(capkit._button(n)):
            names.append(n)
    r = badge.report
    sip = r is not None and r["held"] & capkit.SIP
    puff = r is not None and r["held"] & capkit.PUFF
    screen.font = SMALL
    screen.pen = HOT if sip else DIM
    screen.text("SIP", x, y + w + 2)
    screen.pen = HOT if puff else DIM
    screen.text("PUFF", x + w - screen.measure_text("PUFF")[0], y + w + 2)
    screen.pen = INK
    screen.text(" ".join(names), x, y + w + 12)
    pad = badge.pad_held
    if pad is not None:
        screen.pen = HOT if pad else DIM
        screen.text("pad " + ("".join(n for n in "UDLRXBYA+-" if n in pad) or "-"), x, y + w + 22)


def update():
    global sel

    if badge.pressed(BUTTON_UP):
        sel = (sel - 1) % len(ITEMS)
    if badge.pressed(BUTTON_DOWN):
        sel = (sel + 1) % len(ITEMS)
    if badge.pressed(BUTTON_A):
        change(-1)
    if badge.pressed(BUTTON_C):
        change(1)
    if badge.pressed(BUTTON_B):
        change(1)

    screen.pen = BG
    screen.clear()

    screen.font = TITLE
    screen.pen = INK
    screen.text("Cap Setup", 4, 1)
    screen.font = SMALL
    if badge.cap_alive:
        screen.pen = HOT
        status = "cap connected"
    elif badge.pad_alive:
        screen.pen = HOT
        status = "pad + stick" if badge.stick_alive else "pad, no stick"
    else:
        screen.pen = WARN
        status = "no cap or pad"
    w, _ = screen.measure_text(status)
    screen.text(status, screen.width - w - 4, 4)

    y = 20
    top = max(0, min(sel - ROWS // 2, len(ITEMS) - ROWS))
    for i in range(top, min(len(ITEMS), top + ROWS)):
        label, key, values, show = ITEMS[i]
        if i == sel:
            screen.pen = SEL
            screen.shape(shape.rounded_rectangle(2, y - 1, 104, 11, 3))
        screen.pen = INK if i == sel else DIM
        screen.text(label, 6, y)
        value = show(user[key]) if key else show(None)
        vw, _ = screen.measure_text(value)
        screen.pen = HOT if i == sel else INK
        screen.text(value, 102 - vw, y)
        y += 11

    draw_live(112, 22, 44)

    screen.pen = DIM
    if note and badge.ticks < note_until:
        screen.pen = HOT
        hint = note
    else:
        hint = "sip/+ = set   long puff/+- = exit"
    w, _ = screen.measure_text(hint)
    screen.text(hint, max(2, (screen.width - w) / 2), screen.height - 11)

    return None


def on_exit():
    capkit.save_user(user)


run(update)
