# RESTART — read this first

## STATE 2026-12-03 (afternoon) — both sides built and tested off-device; not yet on hardware

- **bunnyfeedingfrenzy `badgeware-port`** (a2e55c7): the Tufty port is written.
  `badge/` is the app folder (`/system/apps/bunny_feeding_frenzy`): BadgewareBackend over
  the real Badgeware builtins (read from pimoroni/tufty2350 + badgeware-docs, not guessed),
  KeyAim, tilt from the Multi-Sensor Stick, HEAD aim + sip/puff clicks from the cap,
  letter picker for initials, baked sprite sheet. Shared files changed only for
  MicroPython (paths via `_compat.py`, data in `/state/bunny_*.json`, no `math.hypot`)
  and to let the backend supply wording and aim/fire choices.
  - Tested: `python tools/badge_sim.py` (PIL stand-in, screenshots in tools/sim_out/),
    `micropython tools/mpy_smoke.py` (whole tour under **real MicroPython 1.26** with
    no-op drawing: every screen, all aim/fire modes, scores and settings saved), desktop
    build still runs.
  - **Not tested:** the real Badgeware drawing calls, fonts, frame rate, the I2C bus.
- **SipNPuff `i2c-target-badge`** (75701f5): adds `tools/deploy_pico.sh` (backs up the
  CIRCUITPY drive, copies modules, sets `output_mode = i2c_target` in the device's own
  config.txt). 13 tests pass. **Not run on the Pico.**
- Handoff §12 Q1 answered (cap = Pico, CircuitPython 10.2.0). Q2 (public / licence) open.
- `mpremote` is installed at `~/.local/share/badgeware-venv/bin/mpremote`.

## Badge controls (as built)

A/C/UP/DOWN aim (hold to speed up) · B = click/throw · A+C pause · UP+DOWN recentre ·
HOME = launcher. Cap: sip or puff = B, double puff = pause. Name entry: UP/DOWN letter,
C next, A back, B save.

## Next (needs the devices on the bench)

1. Badge: back up the drive (disk mode, double-tap RESET), then handoff §6 step 0 via
   mpremote: firmware version, `help('modules')`, buttons, I2C scan, IMU, fps. Record in
   the handoff.
2. `bunnyfeedingfrenzy/tools/deploy.sh` (disk mode) or `--mpremote`; launch from the menu;
   watch `[bff] N fps` on the REPL. Under 20 fps: try `BadgewareBackend(lores=True)`.
3. Pico: `SipNPuff/tools/deploy_pico.sh`; wire GP18→SDA, GP19→SCL, GND→GND (no 3V3);
   look for 0x42 in the badge's scan and `[bff] cap found at 0x42` on the REPL.
4. Gates 3–9 of the handoff §9.

## On the Ventuno

Backups of device drives go to `backups/` here (gitignored). The older standalone
checkout `~/dev/claude/SipNPuff` is superseded by `SipNPuff/` here.
