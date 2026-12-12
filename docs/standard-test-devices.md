> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# Why assistive input devices need standard, affordable test devices

**Claim.** An assistive input device (a sip-and-puff, a switch, a head pointer) is only
as useful as the number of things it can control. The cheapest, most honest way to show
how far it reaches is to test it against **standard, affordable, off-the-shelf
devices**: hardware anyone can buy and use to repeat the test. Ideally the input device
works with each one **unmodified**. Where that is impossible, the gap should be closed
by the **smallest, reversible bridge**, and the gap itself reported as a finding.

This project is a worked example. The Sip-N-Puff cap was tested against the Pimoroni
Tufty 2350 badge and the apps that came on it.

## 1. A standard device is a test anyone can repeat

A one-off test rig proves the input device works with that rig. A standard device
proves more:

* **Reproducible.** Another maker, therapist or user can buy the same badge with the
  same firmware and run the same test. Our results are claims they can check.
* **Affordable and self-contained.** The badge has its own screen, battery and buttons.
  Nothing else is needed at the bedside or the bench: no PC, and no game console.
* **The buttons are a reference.** Every action the cap performs can be checked
  against the badge's own buttons. Did the cap do what pressing B does?
* **The stock apps are a free test battery.** Apps written by someone else, with no
  thought of our device, exercise different input skills:

| input skill | stock apps that test it |
|---|---|
| step through a menu, select | launcher, Gallery, Sense, Clock settings |
| one switch, timed | Plucky Cluck (flap on time) |
| one switch, untimed | Tomato (start / pause) |
| hold vs tap | Hydrate (held 0.8 s = big steps), Alpha Centauri (held boost) |
| 1-D tracking | Tennis (paddle) |
| 2-D continuous steering | Sketchy Sketch, Alpha Centauri, Bee Amazed |
| fast direction changes | Extend a Squirrel (snake) |

A single affordable device therefore covers selection, timing, holding, tracking and
steering.

## 2. Best case: an open interface that feeds everything

The Sip-N-Puff already works **without modification** wherever an open, universal input
path exists:

* **USB HID mouse / keyboard**: any computer, tablet or phone that accepts a USB
  keyboard.
* **Switch jacks for the Xbox Adaptive Controller**: every game on that platform.
* **I2C (Qwiic / STEMMA QT / Qw/ST), with a published report.** This is the third
  standard interface in the eco-system. Many small, affordable devices have this port
  but no USB host. The draft standard is [OIR-I2C.md](../Standards-For-Assistive-Devices/standards/OIR-I2C.md):
  * one plain 8-byte read;
  * eight standard actions with one fixed mapping to keys, gamepad and buttons (UP,
    DOWN, LEFT, RIGHT, SELECT, BACK, HOME, AUX);
  * optional X/Y pointing;
  * optional typed keys as USB HID codes.

That is what "open" should mean for an input device. The host's operating system turns
the device into standard events, and *every* application gets them without knowing the
device exists.

## 3. The common gap: an open port that feeds nothing

Many affordable devices have an open *port* but no open *input path*. The Tufty 2350 is
a clear example:

* It has a standard **Qw/ST (Qwiic / STEMMA QT) I2C port**. Electrically and
  mechanically it is open: the cap plugs in with three wires (SDA, SCL, GND).
* Its USB port is a *device* port, used for power, the REPL and disk mode. It cannot
  take a USB keyboard, so the universal path in §2 is not available. Plugging the cap's
  USB cable into the badge does nothing: both are USB devices, and a keyboard or mouse
  needs a host (a PC, tablet, phone or the XAC) to talk to. Even host-capable firmware
  would not help on its own, because the stock apps only read the five buttons.
* **No stock app reads the I2C port for input.** Every one of the 16 apps reads only the
  five buttons (A, B, C, UP, DOWN), or no input at all. None of them polls the port for "keyboard equivalents".

So the port is open, but nothing listens to it. A user who cannot press buttons cannot
use the badge, even with a cap plugged into the open port.

## 4. The smallest bridge that closes the gap

The bridge has two parts, one on each side of the cable, and both are documented.

1. **The cap speaks a fixed, versioned report.** As an I2C target at 0x42, it answers
   with 8 bytes: sip/puff bits, latched presses and head X/Y
   (`SipNPuff/docs/I2C_TARGET_PROTOCOL.md`). This is a contract, pinned by tests on both
   sides.
2. **The badge turns that report into button presses.** `badge_apps/lib/capkit.py`
   stands in for the badge's button object:
   * head turns become A / C / UP / DOWN;
   * sip or puff becomes B;
   * a long puff becomes HOME.

   The real buttons keep working.

What it took per stock app:

* **Logic changes: none.** Each app gets one guarded block at the top (10 lines, 8 of them code), plus
  a small `cap.json` for its quirks (diagonals, auto-repeat, hold delay). The block is
  generated from the stock file by a script. If the block fails, the app runs exactly
  as it shipped.
* **Coverage: 15 of 16 stock apps.** Mass Storage is the exception; it has nothing to
  control. The launcher is covered too, so the whole badge can be used hands-free.
* **Visible.** A plus on each launcher icon shows the apps that work with the cap. A
  plus by the battery shows that the cap is connected.
* **Configurable** in one place, the new Cap Setup app:
  * cap on/off and head on/off;
  * how far the head must turn;
  * left/right and up/down flips;
  * auto-repeat;
  * the exit-puff time.
* **Reversible.** The install script backs up every stock file it replaces, and one
  command restores them.

## 5. What this shows, and what we ask of device makers

The bridge works, but it is a workaround. It had to be added to every app, and a
firmware update will remove it. The fix belongs in the device's firmware:

> **If a device has an expansion port, its firmware should read that port for standard
> input events and merge them with its own buttons, before any app sees them.**

Then every app, including ones not yet written, is accessible with no changes.
`capkit` is under 500 lines of MicroPython, comments included. A small, documented convention is
enough. We are drafting one: [the Open Input Report over I2C](../Standards-For-Assistive-Devices/standards/OIR-I2C.md). A
device sends standard actions, not sip or puff, so a host that maps the eight actions
once works with every conforming device.

This is the test any affordable device can be put through:

1. Does an open interface feed every app, as USB HID or the XAC switch jacks do?
   Then the input device works unmodified.
2. If not, is there an open port the input device can reach? Then the gap can be closed
   with a small, reversible bridge, and the gap is reported.
3. If neither, the device is closed to people who cannot use its built-in controls. That
   is worth saying out loud.

## Honest status (2026-12-04)

* **Proven on the badge.** Sip/puff over the I2C link: the owner played Bunny Feeding
  Frenzy by sip and puff on 2026-12-03.
* **Deployed, not yet seen running.** The stock-app bridge is on the badge, tested so
  far on the PC only: unit tests, MicroPython, and a smoke run with a fake cap.
* **Unproven.** Head steering, which needs the cap's IMU.
* **Known cost.** Polling the cap costs frame rate, because the Pico holds the bus while
  it builds each report. The game fell from about 40 to about 22 fps with the cap
  attached. capkit polls at most every 40 ms to limit this.
