"""capkit without hardware: a fake badge, a fake cap link and a fake clock."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import capkit  # noqa: E402

FULL = 32767 / 30.0     # LSB per degree at the default 30 deg range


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


class FakeBadge:
    def __init__(self):
        self.ticks = 0
        self.ticks_delta = 16
        self.down = set()
        self.hit = set()

    def pressed(self, b=None):
        return list(self.hit) if b is None else b in self.hit

    def held(self, b=None):
        return list(self.down) if b is None else b in self.down

    def released(self, b=None):
        return [] if b is None else False

    def mode(self, m=None):
        return m

    def battery_level(self):
        return 77


class FakeLink:
    def __init__(self):
        self.last = None
        self.next = None
        self.recentred = 0

    def poll(self, now):
        r, self.next = self.next, None
        if r is not None:
            self.last = r
        return r if r is not None else None

    def recenter(self):
        self.recentred += 1


def rep(held=0, pressed=0, x=0.0, y=0.0):
    return {"held": held, "pressed": pressed, "x": int(x * FULL), "y": int(y * FULL),
            "xy_valid": True, "relative": False, "fault": False}


@pytest.fixture
def env(monkeypatch):
    clk = Clock()
    monkeypatch.setattr(capkit, "time", clk)
    monkeypatch.setattr(capkit, "_kit", None)
    monkeypatch.setattr(capkit, "load_user", lambda: {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS})
    bd, link = FakeBadge(), FakeLink()
    kit = capkit.install(None, real=bd, link=link)
    homes = []
    monkeypatch.setattr(kit, "_home", lambda: homes.append(clk.t))

    def frame(report=None, dt=50):
        clk.t += dt
        bd.ticks = clk.t
        link.next = report
        kit.pressed("BUTTON_B")          # any query runs the frame
    frame(rep())                         # neutral read arms the kit
    return kit, bd, link, clk, frame, homes


def test_needs_neutral_before_anything(monkeypatch):
    clk = Clock()
    monkeypatch.setattr(capkit, "time", clk)
    monkeypatch.setattr(capkit, "_kit", None)
    monkeypatch.setattr(capkit, "load_user", lambda: {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS})
    bd, link = FakeBadge(), FakeLink()
    kit = capkit.install(None, real=bd, link=link)
    for _ in range(3):                   # the sip that launched the app is still held
        clk.t += 50; bd.ticks = clk.t; link.next = rep(held=capkit.SIP, pressed=capkit.SIP)
        assert not kit.pressed("BUTTON_B") and not kit.held("BUTTON_B")
    clk.t += 50; bd.ticks = clk.t; link.next = rep()
    assert not kit.pressed("BUTTON_B")   # this read arms it
    clk.t += 50; bd.ticks = clk.t; link.next = rep(held=capkit.SIP, pressed=capkit.SIP)
    assert kit.pressed("BUTTON_B")


def test_sip_hold_press_held_release(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(held=capkit.SIP, pressed=capkit.SIP))
    assert kit.pressed("BUTTON_B") and kit.held("BUTTON_B")
    assert kit.pressed("BUTTON_B")       # same frame: still pressed for every check
    frame(None, dt=10)                   # a frame between polls
    assert not kit.pressed("BUTTON_B") and kit.held("BUTTON_B")
    frame(rep(held=capkit.SIP))
    assert kit.held("BUTTON_B") and not kit.released("BUTTON_B")
    frame(rep())
    assert kit.released("BUTTON_B") and not kit.held("BUTTON_B")


def test_quick_puff_presses_then_releases(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(pressed=capkit.PUFF))      # pressed and let go between two reads
    assert kit.pressed("BUTTON_B") and kit.held("BUTTON_B")
    frame(None, dt=10)
    assert kit.released("BUTTON_B") and not kit.held("BUTTON_B") and not kit.pressed("BUTTON_B")


def test_head_right_presses_c_and_repeats(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(x=15))
    assert kit.pressed("BUTTON_C") and kit.held("BUTTON_C")
    assert not kit.pressed("BUTTON_A")
    frame(rep(x=15))
    assert not kit.pressed("BUTTON_C")
    presses = 0
    for _ in range(20):                  # 1 s more held: repeat after 600 ms, then every 300
        frame(rep(x=15))
        presses += kit.pressed("BUTTON_C")
    assert presses == 2
    frame(rep(x=0))
    assert kit.released("BUTTON_C") and not kit.held("BUTTON_C")


def test_hysteresis(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(y=-13))
    assert kit.pressed("BUTTON_UP")
    frame(rep(y=-8))                     # under on (12) but over off (7.2): still held
    assert kit.held("BUTTON_UP")
    frame(rep(y=-7))
    assert not kit.held("BUTTON_UP")
    frame(rep(y=11))                     # under on the other way: nothing
    assert not kit.held("BUTTON_DOWN")


def test_one_axis_unless_diagonals(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(x=20, y=14))
    assert kit.held("BUTTON_C") and not kit.held("BUTTON_DOWN")
    kit.configure(None, diagonals=True)
    frame(rep()); frame(rep(x=20, y=14))
    assert kit.held("BUTTON_C") and kit.held("BUTTON_DOWN")


def test_invert_and_left(env):
    kit, bd, link, clk, frame, _ = env
    kit.cfg["invert_x"] = True
    frame(rep(x=15))
    assert kit.pressed("BUTTON_A") and not kit.held("BUTTON_C")


def test_long_puff_goes_home(env):
    kit, bd, link, clk, frame, homes = env
    for _ in range(30):                  # 1.5 s
        frame(rep(held=capkit.PUFF))
    assert homes == []
    for _ in range(12):
        frame(rep(held=capkit.PUFF))
    assert homes


def test_no_home_in_launcher(env):
    kit, bd, link, clk, frame, homes = env
    kit.cfg["home"] = False
    for _ in range(80):
        frame(rep(held=capkit.PUFF))
    assert homes == []


def test_double_sip_recentres(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(pressed=capkit.SIP | capkit.DOUBLE_SIP))
    assert link.recentred == 1


def test_real_buttons_still_work_and_merge(env):
    kit, bd, link, clk, frame, _ = env
    bd.hit = {"BUTTON_A"}
    frame(rep(pressed=capkit.SIP))
    assert kit.pressed("BUTTON_A") and kit.pressed("BUTTON_B")
    assert sorted(kit.pressed()) == ["BUTTON_A", "BUTTON_B"]
    assert "BUTTON_B" in kit.held()
    assert kit.ticks == bd.ticks and kit.ticks_delta == 16 and kit.battery_level() == 77


def test_cap_lost_releases_everything(env):
    kit, bd, link, clk, frame, _ = env
    frame(rep(held=capkit.SIP, pressed=capkit.SIP, x=20))
    assert kit.held("BUTTON_B") and kit.held("BUTTON_C")
    link.last = None                     # the link gave up
    frame(None)
    assert kit.released("BUTTON_B") and kit.released("BUTTON_C")
    assert not kit.held("BUTTON_B") and not kit.held("BUTTON_C")


def test_error_switches_cap_off_not_the_app(env):
    kit, bd, link, clk, frame, _ = env

    def boom(now):
        raise RuntimeError("bus")
    link.poll = boom
    frame(None)
    bd.hit = {"BUTTON_B"}
    frame(None)
    assert kit.pressed("BUTTON_B")       # the real button still works


def test_held_after_ms(env):
    kit, bd, link, clk, frame, _ = env
    kit.cfg["held_after_ms"] = 500
    frame(rep(x=-20))
    assert kit.pressed("BUTTON_A") and not kit.held("BUTTON_A")
    for _ in range(10):
        frame(rep(x=-20))
    assert kit.held("BUTTON_A")


def test_disabled_does_nothing(env):
    kit, bd, link, clk, frame, _ = env
    kit.cfg["enabled"] = False
    frame(rep(held=capkit.SIP, pressed=capkit.SIP, x=20))
    assert not kit.pressed("BUTTON_B") and not kit.held("BUTTON_C")


def test_app_json_and_user_precedence(tmp_path, monkeypatch):
    (tmp_path / "cap.json").write_text('{"diagonals": true, "on_deg": 5, "puff": "A"}')
    monkeypatch.setattr(capkit, "_kit", None)
    monkeypatch.setattr(capkit, "load_user", lambda: {**{k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS}, "on_deg": 18})
    kit = capkit.install(str(tmp_path), real=FakeBadge(), link=FakeLink())
    assert kit.cfg["diagonals"] is True and kit.cfg["puff"] == "A"
    assert kit.cfg["on_deg"] == 18       # the user's setting wins over the app's


def test_shipped_cap_json_files_are_valid():
    import json
    root = os.path.join(os.path.dirname(__file__), "..", "apps")
    n = 0
    for app in sorted(os.listdir(root)):
        p = os.path.join(root, app, "cap.json")
        if os.path.exists(p):
            d = json.load(open(p))
            assert set(d) <= set(capkit.DEFAULTS) | {"note"}, (app, set(d) - set(capkit.DEFAULTS))
            for k in ("sip", "puff"):
                assert d.get(k, "B") in ("A", "B", "C", "UP", "DOWN")
            n += 1
    assert n >= 15


def test_link_finds_the_cap_at_a_block_address_then_at_0x42(monkeypatch):
    """The real driver inside _Link: no address configured, so it searches."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "SipNPuff", "host", "micropython"))
    monkeypatch.setattr(capkit, "time", Clock())
    logs = []
    monkeypatch.setattr(capkit, "_log", logs.append)

    class Bus:
        def __init__(self, at):
            self.at, self.reads = at, []

        def readfrom_into(self, addr, buf):
            self.reads.append(addr)
            if addr != self.at:
                raise OSError(5, "ENXIO")
            buf[:] = bytes([0x11, 0, 0, 0, 0, 0, 0, 0])   # report version 1, counter 1

    for at in (0x65, 0x42):
        bus = Bus(at)
        link = capkit._Link(capkit.DEFAULTS["addr"], i2c=bus)
        assert link.poll(0) is not None
        assert logs[-1] == "cap found at 0x%02X" % at
        assert set(bus.reads) <= {0x64, 0x65, 0x66, 0x67, 0x42}


def test_head_stuck_off_centre_recentres_then_arms(monkeypatch):
    """Bench 2026-12-04: the cap's zero pose was taken off the head, so every read
    said 'turned far right'; the kit never armed and nothing on the menu moved."""
    clk = Clock()
    monkeypatch.setattr(capkit, "time", clk)
    monkeypatch.setattr(capkit, "_kit", None)
    monkeypatch.setattr(capkit, "load_user", lambda: {k: capkit.DEFAULTS[k] for k in capkit.USER_KEYS})
    bd, link = FakeBadge(), FakeLink()
    kit = capkit.install(None, real=bd, link=link)

    def frame(x):
        clk.t += 50; bd.ticks = clk.t; link.next = rep(x=x)
        return kit.pressed("BUTTON_C")

    for _ in range(int(capkit.ARM_WAIT_MS / 50) - 1):    # off-centre: wait, no presses
        assert not frame(29.0)
    assert link.recentred == 0
    assert not frame(29.0) and not frame(29.0)          # ARM_WAIT_MS passed: recentre sent
    assert link.recentred == 1
    assert not frame(29.0)                              # cap not caught up yet: still waiting
    assert not frame(0.0)                               # neutral read arms it
    assert frame(25.0)                                  # head right now works
    assert link.recentred == 1
