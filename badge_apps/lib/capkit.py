"""capkit -- run the stock Badgeware apps from the T-Rex Sip-N-Puff cap, or from a
Qw/ST Pad plus the Multi-Sensor Stick.

One line in an app swaps the badge's button object for a stand-in that adds the
cap's input to the real buttons (the buttons keep working):

    import capkit
    badge = capkit.install("/system/apps/<app>")     # module global shadows the builtin

    head turned left / right   -> BUTTON_A / BUTTON_C      (yaw past "on_deg")
    head tilted up / down      -> BUTTON_UP / BUTTON_DOWN  (pitch past "on_deg")
    sip, puff                  -> BUTTON_B (each app's cap.json may map them elsewhere)
    double sip                 -> recentre: the head's zero pose = where it points now
    puff held "home_s" seconds -> HOME (machine.reset(), like the HOME button)

Settings, in order of precedence:
  1. the user's settings, State "capkit" (written by the Cap Setup app);
  2. the app's own cap.json (mapping quirks: diagonals, repeat, held_after_ms, sip/puff);
  3. DEFAULTS below.

The cap is the SipNPuff Pico on the Qw/ST port (I2C0, GP4/GP5), read through
sipnpuff_badge.py (copied next to this file), which looks for it at the standard
block 0x64-0x67 and then at 0x42 (today's cap).  It is polled at most every
"poll_ms"; while it is absent it is retried once a second, so a badge without a
cap pays five NACKs a second.  A press is never lost between polls: the
Pico latches it until a read completes.  Head events are on/off with hysteresis
(on past on_deg, off under on_deg * 0.6); a held direction auto-repeats its
press after repeat_delay_ms every repeat_ms (repeat_ms 0 = off).

New frames are detected from badge.ticks (a per-frame snapshot in Badgeware).
After install() nothing is passed on until the cap is neutral (no sip/puff held,
head centred), so the sip that launched an app does not leak into it.
Anything that goes wrong in here is printed once and the cap is switched off:
the app itself must never crash because of the cap.

Pad + stick (no cap): Pimoroni's Qw/ST Pad (qwstpad_badge.py) and the Multi-Sensor
Stick (stick_tilt.py) on the same Qw/ST port.

    either direction pad (D-pad, or X/B/Y/A by position) -> UP / DOWN / A / C
    +                          -> "plus" (B; selects in the launcher)
    -                          -> "minus" (B in apps; nothing in the launcher)
    - held recal_ms            -> recentre: the stick's (and the cap's) zero = this pose
    + and - held pad_home_ms   -> HOME (off in the launcher)
    head tilt (the stick)      -> arrows, exactly like the cap's head (on_deg, flips, repeat)

The stick steers only while a pad is connected and no cap is (a stick alone, held in
the hand, must not move the menu).  Its zero pose is kept in State "capkit_zero".
Buttons held on the pad when an app starts are ignored until they are let go, so the
+ that launched an app does not press B in it.
"""

import time

__version__ = "1.1"

DEFAULTS = {
    # user settings (Cap Setup)
    "enabled": True,        # cap input on at all
    "head": True,           # head steering on
    "on_deg": 12,           # head angle that presses a direction
    "invert_x": False,
    "invert_y": False,
    "repeat_ms": 300,       # auto-repeat of a held head direction; 0 = off
    "home_s": 2,            # long puff -> HOME; 0 = off
    "pad": True,            # Qw/ST Pad buttons
    "tilt": True,           # with the pad and no cap: head tilt from the Multi-Sensor Stick
    # app quirks (cap.json)
    "diagonals": False,     # both axes at once (drawing, flying); else the larger one wins
    "repeat": True,         # the app wants auto-repeat at all
    "repeat_delay_ms": 600,
    "held_after_ms": 0,     # report a head direction as held only after this long
    "sip": "B",
    "puff": "B",
    "recenter": "double_sip",
    "home": True,           # the long-puff / + and - HOME gestures (off in the launcher)
    "plus": "B",            # pad + (any of A B C UP DOWN, or None)
    "minus": "B",           # pad - (the launcher: None)
    "recal_ms": 1500,       # pad - held this long: recentre
    "pad_home_ms": 3000,    # pad + and - held this long: HOME (1 s reset apps by accident)
    # link
    "addr": None,           # None: search 0x64-0x67 (the standard block), then 0x42 (today's cap)
    "poll_ms": 40,
    "xy_range_deg": 30,     # must match the Pico's i2c_target_xy_range_deg
}
USER_KEYS = ("enabled", "head", "on_deg", "invert_x", "invert_y", "repeat_ms", "home_s", "pad", "tilt")
PAD_DIR = {"up": "UP", "down": "DOWN", "left": "A", "right": "C"}
LIB_DIR = "/system/lib"
SDA_PIN, SCL_PIN, FREQ, TIMEOUT_US = 4, 5, 100_000, 50_000
RETRY_MS = 1000
LOST_AFTER = 8          # consecutive failed reads before the cap counts as lost
ARM_WAIT_MS = 2000      # head still off-centre this long after an app starts: recentre

SIP, PUFF, DOUBLE_SIP, DOUBLE_PUFF = 0x01, 0x02, 0x04, 0x08

_kit = None
_bus = None


def _log(msg):
    print("[capkit] " + msg)


def load_user():
    """The user's settings (only USER_KEYS), defaults filled in."""
    s = {k: DEFAULTS[k] for k in USER_KEYS}
    try:
        from badgeware import State
        State.load("capkit", s)
    except Exception as e:   # noqa: BLE001 -- no State outside the badge
        _log("settings not loaded: %s" % e)
    return s


def save_user(s):
    try:
        from badgeware import State
        State.save("capkit", {k: s[k] for k in USER_KEYS})
        return True
    except Exception as e:   # noqa: BLE001
        _log("settings not saved: %s" % e)
        return False


def _lib():
    import sys
    if LIB_DIR not in sys.path:
        sys.path.append(LIB_DIR)


def _shared_i2c():
    """One I2C0 object for the cap, the pad and the stick."""
    global _bus
    if _bus is None:
        from machine import I2C, Pin
        _bus = I2C(0, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=FREQ, timeout=TIMEOUT_US)
    return _bus


def load_zero():
    z = {"g0": None}
    try:
        from badgeware import State
        State.load("capkit_zero", z)
    except Exception:        # noqa: BLE001
        pass
    g0 = z.get("g0")
    return tuple(g0) if g0 and len(g0) == 3 else None


def save_zero(g0):
    try:
        from badgeware import State
        State.save("capkit_zero", {"g0": list(g0)})
    except Exception as e:   # noqa: BLE001
        _log("stick zero not saved: %s" % e)


def _make_pad():
    try:
        _lib()
        from qwstpad_badge import Pad
        return Pad(_shared_i2c())
    except Exception as e:   # noqa: BLE001
        _log("pad off: %s" % e)
        return None


def _make_stick():
    try:
        _lib()
        import stick_tilt
        return stick_tilt.Stick(_shared_i2c())
    except Exception as e:   # noqa: BLE001
        _log("stick off: %s" % e)
        return None


def _load_app(app_dir):
    if not app_dir:
        return {}
    try:
        import json
        with open(app_dir + "/cap.json") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:        # noqa: BLE001 -- no cap.json: defaults
        return {}


class _Link:
    """The cap: retry while absent, tolerate the odd missed read."""

    def __init__(self, addr, i2c=None):
        self.addr = addr
        self.snp = None
        self.last = None
        self._next_try = 0
        self._misses = 0
        try:
            _lib()
            from sipnpuff_badge import SipNPuff
            self.snp = SipNPuff(i2c if i2c is not None else _shared_i2c(), addr)
        except Exception as e:   # noqa: BLE001
            _log("cap link off: %s" % e)

    def poll(self, now):
        if self.snp is None:
            return None
        if self.last is None and time.ticks_diff(now, self._next_try) < 0:
            return None
        r = self.snp.poll()
        if r is None:
            if self.last is not None:
                self._misses += 1
                if self._misses < LOST_AFTER:
                    return None
                _log("cap lost")
            self._next_try = time.ticks_add(now, RETRY_MS)
        elif self.last is None:
            _log("cap found at 0x%02X" % self.snp.addr)
        self._misses = 0
        self.last = r
        return r

    def recenter(self):
        if self.snp is not None and self.last is not None:
            self.snp.recenter()


class _Axis:
    """One head axis -> -1 / 0 / +1 with hysteresis."""

    def __init__(self):
        self.state = 0

    def update(self, deg, on):
        off = on * 0.6
        s = self.state
        if s > 0 and deg < off:
            s = 0
        elif s < 0 and deg > -off:
            s = 0
        if s == 0:
            if deg > on:
                s = 1
            elif deg < -on:
                s = -1
        self.state = s
        return s


class CapBadge:
    """Stands in for the Badgeware `badge` object: real buttons OR cap events."""

    def __init__(self, real, link=None, pad=None, stick=None):
        self._real = real
        self._link = link
        self._pad = pad
        self._stick = stick
        self._g0 = None          # the stick's rest reading (zero pose), in g
        self._tilt = None        # the stick's (roll, pitch) from the last poll
        self._g = None           # the stick's last reading
        self.cfg = dict(DEFAULTS)
        self.app = None
        self._b = {}
        self._frame = None
        self._dead = False
        self._x = _Axis()
        self._y = _Axis()
        self._next_poll = 0
        self._p = set()          # pressed this frame
        self._r = set()          # released this frame
        self._held = set()       # held now (sip/puff)
        self._hdirs = {}         # head direction button -> time it went on
        self._rep = {}           # head direction button -> next auto-repeat time
        self._pend_r = set()     # releases due next frame
        self._puff_since = None
        self._armed = False
        self._arm_since = None
        self._pad_down = set()   # badge buttons the pad holds now
        self._pad_block = None   # pad buttons held at start: ignored until let go
        self._minus_since = None
        self._recal_done = False
        self._chord_since = None

    # -- setup -----------------------------------------------------------
    def configure(self, app_dir=None, force=False, **over):
        cfg = dict(DEFAULTS)
        cfg.update(_load_app(app_dir))
        cfg.update(over)
        cfg.update(load_user())
        if force:
            cfg["enabled"] = True
            cfg["head"] = True
            cfg["pad"] = True
            cfg["tilt"] = True
        self.cfg = cfg
        self.app = app_dir
        self._b = {}
        for n in ("A", "B", "C", "UP", "DOWN"):
            self._b[n] = _button(n)
        self._reset_state()
        if cfg["enabled"] and self._link is None:
            self._link = _Link(cfg["addr"])
        if cfg["pad"] and self._pad is None:
            self._pad = _make_pad()
        return self

    def _reset_state(self):
        self._p = set()
        self._r = set()
        self._held = set()
        self._hdirs = {}
        self._rep = {}
        self._pend_r = set()
        self._puff_since = None
        self._armed = False
        self._arm_since = None
        self._x.state = 0
        self._y.state = 0
        self._frame = None
        self._pad_down = set()
        self._pad_block = None
        self._minus_since = None
        self._recal_done = False
        self._chord_since = None
        self._tilt = None

    @property
    def cap_alive(self):
        return self._link is not None and self._link.last is not None

    @property
    def pad_alive(self):
        return self._pad is not None and self._pad.alive

    @property
    def stick_alive(self):
        return self._tilt is not None

    @property
    def alive(self):
        """the cap or the pad is connected (the launcher's plus by the battery)"""
        return self.cap_alive or self.pad_alive

    @property
    def pad_held(self):
        """pad button names held now (for Cap Setup's live view)"""
        return self._pad.held if self.pad_alive else None

    def _stick_on(self):
        c = self.cfg
        return c["pad"] and c["tilt"] and self.pad_alive and not self.cap_alive

    @property
    def report(self):
        return self._link.last if self._link is not None else None

    def head_deg(self):
        """(x, y) in degrees after the flips -- from the cap (yaw, pitch) or, with the pad
        and no cap, the stick (roll, pitch) -- or None."""
        if self.cap_alive:
            r = self.report
            if r is None or not r["xy_valid"] or r["relative"]:
                return None
            k = self.cfg["xy_range_deg"] / 32767.0
            x = r["x"] * k
            y = r["y"] * k
        elif self._tilt is not None and self._stick_on():
            x, y = self._tilt
        else:
            return None
        if self.cfg["invert_x"]:
            x = -x
        if self.cfg["invert_y"]:
            y = -y
        return (x, y)

    def recenter(self):
        if self._link is not None:
            self._link.recenter()
        if self._g is not None:
            self._g0 = self._g
            self._tilt = (0.0, 0.0)
            save_zero(self._g0)
        self._x.state = 0
        self._y.state = 0

    # -- per frame -------------------------------------------------------
    def _tick(self):
        if self._dead:
            return
        t = self._real.ticks
        if t == self._frame:
            return
        self._frame = t
        try:
            self._step(time.ticks_ms())
        except Exception as e:   # noqa: BLE001 -- never take the app down
            self._dead = True
            self._p = set()
            self._r = set()
            self._held = set()
            self._hdirs = {}
            _log("off after error: %r" % e)

    def _step(self, now):
        self._p = set()
        self._r = self._pend_r
        self._pend_r = set()
        for b in self._r:               # a quick sip: held for one frame, released now
            self._held.discard(b)
        cfg = self.cfg
        if time.ticks_diff(now, self._next_poll) >= 0:
            self._next_poll = time.ticks_add(now, cfg["poll_ms"])
            if cfg["enabled"] and self._link is not None:
                r = self._link.poll(now)
                if r is not None:
                    self._from_report(r, now)
                elif self._link.last is None:
                    # no cap: let go of sip/puff, and of the head unless the stick has it
                    self._drop_all(keep_head=self._stick_on())
            if self._stick_on():
                self._from_stick(now)
            elif self._tilt is not None:
                self._tilt = None
                if not self.cap_alive:
                    self._drop_all()
        if cfg["pad"] and self._pad is not None:
            self._from_pad(now)
        self._repeat(now)

    def _drop_all(self, keep_head=False):
        for b in self._held:
            self._r.add(b)
        self._held = set()
        self._puff_since = None
        if keep_head:
            return
        for b in self._hdirs:
            self._r.add(b)
        self._hdirs = {}
        self._rep = {}
        self._puff_since = None
        self._armed = False
        self._arm_since = None

    def _head_axes(self):
        cfg = self.cfg
        head = self.head_deg() if cfg["head"] else None
        if head is not None:
            dx = self._x.update(head[0], cfg["on_deg"])
            dy = self._y.update(head[1], cfg["on_deg"])
        else:
            dx = dy = 0
            self._x.state = self._y.state = 0
        return head, dx, dy

    def _arm(self, busy, dx, dy, now):
        """True once the inputs have been neutral since this app started."""
        if self._armed:
            return True
        # wait for a neutral cap; drop whatever was latched before this app
        if busy:
            return False
        if dx or dy:
                # A head that stays off-centre (a stale zero pose, or the cap put on
                # after it started) would never read neutral, and this wait would
                # also swallow the double-sip recentre: a deadlock seen on the badge
                # 2026-12-04. After ARM_WAIT_MS, take this pose as the centre.
                # Arming still waits for the neutral read that follows (the cap
                # applies a recentre a frame or two later).
            if self._arm_since is None:
                self._arm_since = now
            elif time.ticks_diff(now, self._arm_since) >= ARM_WAIT_MS:
                _log("head off-centre at start: recentred")
                self.recenter()
                self._arm_since = now
            return False
        self._arm_since = None
        self._armed = True
        return False

    def _from_stick(self, now):
        g = self._stick_read()
        if g is None:
            return
        if self._g0 is None:
            self._g0 = load_zero() or g
        import stick_tilt
        self._tilt = stick_tilt.angles(g, self._g0)
        head, dx, dy = self._head_axes()
        if not self._arm(False, dx, dy, now):
            return
        self._apply_head(head, dx, dy, now)

    def _stick_read(self):
        if self._stick is None:
            self._stick = _make_stick()
            if self._stick is None:
                self.cfg["tilt"] = False
                return None
        g = self._stick.accel()
        if g is not None:
            self._g = g
        return g

    def _from_report(self, r, now):
        cfg = self.cfg
        held, pressed = r["held"], r["pressed"]
        head, dx, dy = self._head_axes()
        if not self._arm(held & (SIP | PUFF), dx, dy, now):
            return
        # gestures
        if pressed & DOUBLE_SIP and cfg["recenter"] == "double_sip":
            self.recenter()
            dx = dy = 0
        if held & PUFF:
            if self._puff_since is None:
                self._puff_since = now
            elif cfg["home"] and cfg["home_s"] and \
                    time.ticks_diff(now, self._puff_since) >= cfg["home_s"] * 1000:
                _log("long puff: HOME")
                self._home()
        else:
            self._puff_since = None
        # sip / puff -> buttons
        down = set()
        hit = set()
        for bit, key in ((SIP, "sip"), (PUFF, "puff")):
            b = self._b.get(cfg[key])
            if b is None:
                continue
            if held & bit:
                down.add(b)
            if pressed & bit:
                hit.add(b)
        for b in hit:
            self._p.add(b)
            if b not in down:            # pressed and let go between two reads
                self._pend_r.add(b)
        for b in self._held:
            if b not in down and b not in hit:
                self._r.add(b)
        self._held = down | hit
        self._apply_head(head, dx, dy, now)

    def _apply_head(self, head, dx, dy, now):
        """head -> arrows"""
        cfg = self.cfg
        if dx and dy and not cfg["diagonals"]:
            if abs(head[0]) >= abs(head[1]):
                dy = 0
            else:
                dx = 0
        want = set()
        if dx:
            want.add(self._b["C"] if dx > 0 else self._b["A"])
        if dy:
            want.add(self._b["DOWN"] if dy > 0 else self._b["UP"])
        for b in list(self._hdirs):
            if b not in want:
                del self._hdirs[b]
                self._rep.pop(b, None)
                self._r.add(b)
        for b in want:
            if b not in self._hdirs:
                self._hdirs[b] = now
                self._p.add(b)
                if cfg["repeat"] and cfg["repeat_ms"]:
                    self._rep[b] = time.ticks_add(now, cfg["repeat_delay_ms"])

    def _from_pad(self, now):
        cfg = self.cfg
        names = self._pad.poll(now)
        if names is None:                    # no pad (or just lost): let go of everything
            for b in self._pad_down:
                self._r.add(b)
            self._pad_down = set()
            self._pad_block = None
            self._minus_since = self._chord_since = None
            return
        if self._pad_block is None:
            self._pad_block = set(names)     # held as the app started: ignore until let go
        self._pad_block &= names
        live = names - self._pad_block
        plus, minus = "+" in live, "-" in live
        # + and - together: HOME
        if plus and minus:
            if self._chord_since is None:
                self._chord_since = now
            elif cfg["home"] and time.ticks_diff(now, self._chord_since) >= cfg["pad_home_ms"]:
                _log("+ and - held: HOME")
                self._home()
        else:
            self._chord_since = None
        # - held alone: recentre, once per hold
        if minus and not plus:
            if self._minus_since is None:
                self._minus_since = now
            elif not self._recal_done and time.ticks_diff(now, self._minus_since) >= cfg["recal_ms"]:
                _log("- held: recentred")
                self.recenter()
                self._recal_done = True
        else:
            self._minus_since = None
            self._recal_done = False
        # buttons
        want = set()
        for n in live:
            d = _pad_dir(n)
            key = PAD_DIR[d] if d else cfg["plus"] if n == "+" else cfg["minus"] if n == "-" else None
            b = self._b.get(key) if key else None
            if b is not None:
                want.add(b)
        for b in want:
            if b not in self._pad_down:
                self._p.add(b)
        for b in self._pad_down:
            if b not in want:
                self._r.add(b)
        self._pad_down = want

    def _repeat(self, now):
        step = self.cfg["repeat_ms"]
        for b in list(self._rep):
            if time.ticks_diff(now, self._rep[b]) >= 0:
                self._p.add(b)
                self._rep[b] = time.ticks_add(now, step)

    def _home(self):
        import machine
        machine.reset()

    def _head_held(self, b):
        since = self._hdirs.get(b)
        if since is None:
            return False
        wait = self.cfg["held_after_ms"]
        return not wait or time.ticks_diff(time.ticks_ms(), since) >= wait

    # -- the badge API the apps use ---------------------------------------
    def pressed(self, b=None):
        self._tick()
        if b is None:
            out = list(self._real.pressed())
            for x in self._p:
                if x not in out:
                    out.append(x)
            return out
        return bool(self._real.pressed(b)) or b in self._p

    def held(self, b=None):
        self._tick()
        if b is None:
            out = list(self._real.held())
            for x in self._held:
                if x not in out:
                    out.append(x)
            for x in self._hdirs:
                if x not in out and self._head_held(x):
                    out.append(x)
            for x in self._pad_down:
                if x not in out:
                    out.append(x)
            return out
        return bool(self._real.held(b)) or b in self._held or self._head_held(b) or b in self._pad_down

    def released(self, b=None):
        self._tick()
        if b is None:
            out = list(self._real.released())
            for x in self._r:
                if x not in out:
                    out.append(x)
            return out
        return bool(self._real.released(b)) or b in self._r

    @property
    def ticks(self):
        return self._real.ticks

    @property
    def ticks_delta(self):
        return self._real.ticks_delta

    def mode(self, *a):
        return self._real.mode(*a)

    def poll(self, *a):
        return self._real.poll(*a)

    def caselights(self, *a):
        return self._real.caselights(*a)

    def is_charging(self):
        return self._real.is_charging()

    def battery_level(self):
        return self._real.battery_level()

    def __getattr__(self, name):        # anything else goes to the real badge
        return getattr(self._real, name)


def _builtin(name, *default):
    """A name the firmware put in builtins (badge, BUTTON_A, ...).

    Badgeware adds these with `builtins.badge = ...`. On MicroPython that lands in an
    override dict which a bare name sees but getattr(builtins, name) does NOT (found on
    the badge 2026-12-04), so look the name up the way an app's code would."""
    try:
        return eval(name, {})
    except NameError:
        if default:
            return default[0]
        raise


def _pad_dir(name):
    try:
        from qwstpad_badge import DIRS
    except ImportError:
        _lib()
        from qwstpad_badge import DIRS
    return DIRS.get(name)


def _button(name):
    return _builtin("BUTTON_" + name, "BUTTON_" + name)


def _real_badge():
    b = _builtin("badge")
    return b._real if isinstance(b, CapBadge) else b


def install(app_dir=None, force=False, real=None, link=None, pad=None, stick=None, **over):
    """Wrap the badge for this app; returns the stand-in (assign it to `badge`)."""
    global _kit
    if _kit is None:
        _kit = CapBadge(real if real is not None else _real_badge(), link, pad, stick)
    elif real is not None:
        _kit._real = real
    if link is not None:
        _kit._link = link
    if pad is not None:
        _kit._pad = pad
    if stick is not None:
        _kit._stick = stick
    return _kit.configure(app_dir, force=force, **over)


def kit():
    return _kit
