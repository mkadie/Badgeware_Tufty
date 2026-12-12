> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# Stock Badgeware apps on the Sip-N-Puff cap

Every app that came with the Tufty 2350 (firmware `bw-1.29.0`) was reviewed for the
cap. They all use only the five buttons A, B, C, UP and DOWN. No app uses chords or
needs two buttons at once. So one shared layer, `lib/capkit.py`, runs all of them.
It stands in for the `badge` object and adds the cap's input to the real buttons,
which keep working.

| cap | badge |
|---|---|
| turn head left / right | A / C |
| tilt head up / down | UP / DOWN |
| sip or puff | B |
| double sip | recentre (the head's zero pose = where it points now) |
| puff held 2 s | HOME: back to the launcher |

A head direction "presses" past 12° and lets go under 7°. Held past 0.6 s, it
repeats every 0.3 s.

## Without the cap: Qw/ST Pad + Multi-Sensor Stick

(Player's guide: [`docs/pad_and_stick.md`](../docs/pad_and_stick.md). Screenshot of Cap
Setup: `python3 tools/cap_setup_shot.py ../docs/screenshots`.)

The same layer also runs every app from Pimoroni's **Qw/ST Pad** (10 buttons) with the
**Multi-Sensor Stick** for head tilt, both on the badge's Qw/ST port (badge → stick →
pad, the stick in the stick bay or flat on the brim). The cap's buttons keep working
when it is plugged in too; its head pointing wins over the stick.

| pad | badge |
|---|---|
| D-pad, or the face buttons by position (X up, B down, Y left, A right) | UP / DOWN / A / C |
| + | B (selects in the launcher) |
| − | B in apps; nothing in the launcher |
| − held 1.5 s | recentre: this head pose is the zero (the stick's zero is kept across apps) |
| + and − held 3 s | HOME (not in the launcher, nor in Bunny Feeding Frenzy, where both throw) |
| head tilt left/right, nod up/down (the stick) | A / C, UP / DOWN, like the cap's head |

The stick steers only while a pad is connected and no cap is, so a stick held in the
hand never moves the menu. Buttons held on the pad as an app starts are ignored
until they are let go (the + that launched it does not press B inside it). Apps that
need the head to aim continuously (Sketchy Sketch, Alpha Centauri) get on/off
directions from the stick, as from the cap.

Drivers, both in `lib/` and copied to `/system/lib` (and into the game):
* `qwstpad_badge.py`: the pad (a TCA9555), bit map from Pimoroni's qwstpad-micropython.
  It looks at 0x21, 0x25 and 0x27, not 0x23: the stick's light sensor answers there.
* `stick_tilt.py`: roll and pitch from the stick's accelerometer, from its rest pose.
  It works flat on the brim (measured) or standing in the bay (derived, not measured);
  Flip L/R and Flip U/D in Cap Setup fix the signs if needed.

## Review: 15 of 16 stock apps run on the cap (+ the launcher, Cap Setup, the game)

| app | plus | on the cap | cap.json quirk |
|---|---|---|---|
| launcher (menu) | — | head moves the cursor, sip launches; a plus marks each cap app and appears beside the battery while the cap is connected | no HOME gesture (it is home) |
| 30 Minutes To Alpha Centauri | + | fly with the head; sip/puff = boost (held); any press skips the story | diagonals |
| Badge | + | head = held arrows, sip = B | |
| Bee Amazed | + | steer the bee with the head; sip = B | |
| Clock | + | head L/R = clock style; up = dark mode; down = colours; sip = time sync | no repeat |
| Demos | + | head up/down = next / previous demo | |
| Extend a Squirrel | + | steer the snake with the head; sip = start | no repeat |
| Gallery | + | head L/R = previous / next picture | |
| Hydrate | + | sip = menu; head L/R = −/+ 5 ml; held 0.8 s = big steps; down = add; up held = reset | held after 0.8 s, no repeat |
| ISS Tracker | + | head up/down; sip = B (needs WiFi) | |
| Plucky Cluck | + | sip or puff = flap | |
| Sense | + | head L/R = pick a sensor, sip = full view (needs the Multi-Sensor Stick) | |
| Sketchy Sketch | + | draw with the head | diagonals |
| Snarky Sciuridae | + | head L/R = A/C, sip = B | no repeat |
| Tennis | + | head up/down = paddle, sip = serve | |
| Tomato | + | sip = start / pause | |
| Mass Storage | — | nothing to control: it reboots straight into USB disk mode | not patched |
| Bunny Feeding Frenzy | + | its own cap support (fire_badge.py); it only gets the marker | |
| **Cap Setup** (new) | + | settings + live view, below | always cap-on |

## Configuration

* **Cap Setup**, a new app in the launcher, holds the user's settings. They are saved in
  badgeware `State` "capkit" and apply to every cap app:
  * Cap on/off.
  * Head on/off.
  * Turn angle, 6–24°.
  * Flip L/R and flip U/D.
  * Repeat: off / slow / med / fast.
  * Exit puff: off / 1–4 s.
  * Pad on/off, Stick tilt on/off.
  * Recentre.

  It also shows a live view: the head dot against the threshold box (from the cap, or
  the stick with a pad), SIP and PUFF, the buttons being pressed, and the pad's held
  buttons by name. The status line says "cap connected", "pad + stick", "pad, no stick"
  or "no cap or pad". The cap, pad and stick always work inside Cap Setup, so they can
  be switched back on from there.
* **`apps/<app>/cap.json`** holds per-app quirks: `diagonals`, `repeat`, `held_after_ms`,
  `sip`/`puff`/`plus`/`minus` mapping (any of A B C UP DOWN), `recenter`, and `home`. Its presence is
  also what draws the plus on the launcher.

## Files

* `lib/capkit.py`: the layer. It goes to `/system/lib` together with
  `lib/qwstpad_badge.py`, `lib/stick_tilt.py` and
  `SipNPuff/host/micropython/sipnpuff_badge.py`.
* `apps/*`: generated by `tools/make_cap_apps.py <badge drive backup>`. Each one is the
  stock `__init__.py` with a guarded capkit block on top (if capkit fails to load, the
  app runs stock), plus its `cap.json`. The launcher gets three small patches. Re-run
  the tool after a firmware update.
* `tools/deploy_cap_apps.sh --mount /media/$USER/TUFTY`: install in disk mode. It backs
  up every stock file it overwrites to `backups/stock-before-cap-*`. `--restore <that
  dir>` puts them back.

## Tests (no hardware)

```bash
python3 -m pytest tests -q                                       # capkit, pad driver, stick maths
micropython tests/mpy_capkit.py $PWD/lib $PWD/apps                # on real MicroPython + compile every app
micropython tests/mpy_smoke_apps.py $PWD ../backups/tufty-20261203-163016   # Cap Setup + launcher, fake cap
```

## Not verified on the badge yet

* `badge.ticks` is assumed to be a per-frame snapshot. If it is live milliseconds, a
  press could be seen twice.
* The plus marks have not been seen on screen.
* `pressed()` with no arguments is assumed to return a container.
* Head steering needs the cap's IMU, which is still unproven (RESTART.md).
* Sense calls `I2C()` itself and may re-clock the bus to 400 kHz under the cap.
* Pad + stick (2026-12-08): works on the badge (menus, + launch, − recentre, tilt with
  the stick hanging in front of the eyes, the game at ~41 fps). Unchecked: the face
  buttons' positions (X top, B bottom, Y left, A right), the stick in the bay, the pad's
  LED 1, and the 3 s + and − HOME in a stock app.
* Each poll may wait out the Pico's clock stretch. The game lost fps this way, so
  capkit polls at most every 40 ms.
