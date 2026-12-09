"""capkit with a Qw/ST Pad and the Multi-Sensor Stick, no cap: fakes for all three."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import capkit  # noqa: E402
from test_capkit import Clock, FakeBadge, FakeLink, rep  # noqa: E402


class FakePad:
    def __init__(self):
        self.down = set()
        self.present = True
        self.held = None

    @property
    def alive(self):
        return self.held is not None

    def poll(self, now=None):
        self.held = set(self.down) if self.present else None
        return self.held


class FakeStick:
    def __init__(self):
        self.g = (0.0, 0.0, 1.0)            # flat, at rest

    def accel(self):
        return self.g

    def tilt(self, roll=0.0, pitch=0.0):
        """flat-mount reading for a head roll (right +) and nod (down +) in degrees"""
        r, p = math.radians(roll), math.radians(pitch)
        self.g = (math.sin(p), -math.sin(r), math.cos(r) * math.cos(p))


@pytest.fixture
def penv(monkeypatch):
    clk = Clock()
    monkeypatch.setattr(capkit, "time", clk)
    monkeypatch.setattr(capkit, "_kit", None)
    monkeypatch.setattr(capkit, "load_user", lambda: {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS})
    zero = {}
    monkeypatch.setattr(capkit, "load_zero", lambda: zero.get("g0"))
    monkeypatch.setattr(capkit, "save_zero", lambda g0: zero.__setitem__("g0", g0))
    bd, link, pad, stick = FakeBadge(), FakeLink(), FakePad(), FakeStick()
    homes = []

    def make(**over):
        kit = capkit.install(None, real=bd, link=link, pad=pad, stick=stick, **over)
        monkeypatch.setattr(kit, "_home", lambda: homes.append(clk.t))
        return kit

    def frame(kit, dt=50, report=None):
        clk.t += dt
        bd.ticks = clk.t
        link.next = report
        kit.pressed("BUTTON_B")
    return make, frame, pad, stick, link, clk, homes, zero


def test_both_direction_pads_map_by_position(penv):
    make, frame, pad, stick, link, clk, homes, _ = penv
    kit = make()
    frame(kit)
    for name, btn in (("U", "BUTTON_UP"), ("X", "BUTTON_UP"), ("D", "BUTTON_DOWN"), ("B", "BUTTON_DOWN"),
                      ("L", "BUTTON_A"), ("Y", "BUTTON_A"), ("R", "BUTTON_C"), ("A", "BUTTON_C")):
        pad.down = {name}
        frame(kit)
        assert kit.pressed(btn) and kit.held(btn), name
        frame(kit)
        assert not kit.pressed(btn) and kit.held(btn)
        pad.down = set()
        frame(kit)
        assert kit.released(btn) and not kit.held(btn)


def test_plus_and_minus_are_b_in_apps_and_minus_is_nothing_in_the_launcher(penv):
    make, frame, pad, *_ = penv
    kit = make()
    frame(kit)
    for n in ("+", "-"):
        pad.down = {n}
        frame(kit)
        assert kit.pressed("BUTTON_B")
        pad.down = set()
        frame(kit)
    kit = make(home=False, minus=None)
    frame(kit)
    pad.down = {"-"}
    frame(kit)
    assert not kit.pressed("BUTTON_B") and not kit.held("BUTTON_B")
    pad.down = {"+"}
    frame(kit)
    assert kit.pressed("BUTTON_B")


def test_buttons_held_at_start_wait_for_release(penv):
    make, frame, pad, *_ = penv
    pad.down = {"+", "R"}                 # the + that launched the app, still down
    kit = make()
    for _ in range(3):
        frame(kit)
        assert not kit.held("BUTTON_B") and not kit.held("BUTTON_C")
    pad.down = {"R"}
    frame(kit)
    pad.down = {"+", "R"}                 # pressed again: now it counts, R still blocked
    frame(kit)
    assert kit.pressed("BUTTON_B") and not kit.held("BUTTON_C")


def test_hold_minus_recentres_the_stick_once(penv):
    make, frame, pad, stick, link, clk, homes, zero = penv
    kit = make()
    frame(kit)
    stick.tilt(roll=8)                    # under the 12 deg threshold
    frame(kit)
    pad.down = {"-"}
    for _ in range(int(capkit.DEFAULTS["recal_ms"] / 50) + 2):
        frame(kit)
    assert zero["g0"] == stick.g and kit.head_deg() == (0.0, 0.0)
    g = zero["g0"]
    stick.tilt(roll=2)
    for _ in range(40):                   # still held: no second recentre
        frame(kit)
    assert zero["g0"] == g


def test_plus_and_minus_held_go_home_except_in_the_launcher(penv):
    make, frame, pad, stick, link, clk, homes, _ = penv
    kit = make()
    frame(kit)
    pad.down = {"+", "-"}
    for _ in range(25):                   # 1.25 s: a quick double press is no HOME
        frame(kit)
    assert not homes
    for _ in range(int(capkit.DEFAULTS["pad_home_ms"] / 50)):
        frame(kit)
    assert homes
    homes.clear()
    pad.down = set()
    kit = make(home=False, minus=None)
    frame(kit)
    pad.down = {"+", "-"}
    for _ in range(int(capkit.DEFAULTS["pad_home_ms"] / 50) + 5):
        frame(kit)
    assert not homes


def test_stick_tilt_steers_like_the_head(penv):
    make, frame, pad, stick, *_ = penv
    kit = make()
    frame(kit)                            # first read: the zero pose
    frame(kit)                            # neutral: armed
    stick.tilt(roll=20)
    frame(kit)
    assert kit.pressed("BUTTON_C") and kit.held("BUTTON_C")
    stick.tilt(pitch=-20)                 # nod up
    frame(kit)
    assert kit.released("BUTTON_C") and kit.pressed("BUTTON_UP")
    stick.tilt()
    frame(kit)
    assert kit.released("BUTTON_UP")
    assert kit.alive and kit.pad_alive and kit.stick_alive


def test_stick_needs_the_pad_and_gives_way_to_the_cap(penv):
    make, frame, pad, stick, link, *_ = penv
    pad.present = False
    kit = make()
    frame(kit)
    frame(kit)
    stick.tilt(roll=25)
    frame(kit)
    assert not kit.held("BUTTON_C") and kit.head_deg() is None   # stick alone: nothing
    pad.present = True
    stick.tilt()
    kit = make()
    frame(kit, report=rep())              # the cap answers
    frame(kit, report=rep())
    stick.tilt(roll=25)
    frame(kit, report=rep())
    assert not kit.held("BUTTON_C")       # the cap's head (centred) wins
    frame(kit, report=rep(x=20))
    assert kit.held("BUTTON_C")


def test_pad_lost_lets_go(penv):
    make, frame, pad, *_ = penv
    kit = make()
    frame(kit)
    pad.down = {"U", "+"}
    frame(kit)
    assert kit.held("BUTTON_UP") and kit.held("BUTTON_B")
    pad.present = False
    frame(kit)
    assert kit.released("BUTTON_UP") and kit.released("BUTTON_B")
    assert not kit.held("BUTTON_UP") and not kit.alive


def test_flips_apply_to_the_stick(penv, monkeypatch):
    make, frame, pad, stick, *_ = penv
    user = {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS}
    user["invert_x"] = True
    monkeypatch.setattr(capkit, "load_user", lambda: dict(user))
    kit = make()
    frame(kit)
    frame(kit)
    stick.tilt(roll=20)
    frame(kit)
    assert kit.held("BUTTON_A")
