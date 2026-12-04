# RESTART — read this first

## STATE 2026-12-03 (late) — game on the badge with tilt; Pico installed, not yet wired

- **Badge** (firmware `bw-1.29.0`, drive backed up to `backups/tufty-20261203-163016`):
  Bunny Feeding Frenzy installed and confirmed by the owner on hardware: picture right,
  TILT aims right with the Multi-Sensor Stick, AIM FLIP L/R + U/D toggles work and are
  remembered. Measured at 320x240: title 29 fps, play 44 fps.
- Added after owner feedback (bunnyfeedingfrenzy b9f99c7), checked by on-badge screenshots
  (`backups/badge-screens-20261203.png`): QUIT button on the title, credits/ticker thank
  "My 3 Amazing Daughters: Angel, Nova, and Aryana" + "GET YOUR NAME IN THE NEXT VERSION -
  DONATE! TSSFAA.com" (replaces the placeholder sponsors everywhere), badge default
  difficulty 1 (Easy). The badge's saved settings were wiped by a bad on-device write
  (unclosed file) -- the owner must re-pick TILT/flips.
- **Hardware facts learned:** `badge.mode()` replaces the `screen` builtin; the Qw/ST port
  is live only after `import badgeware`; Stick at 0x6A, ~16400 LSB/g, +Y = left tilt
  (negated in `aim_imu.py`); `/system` read-only over mpremote (install by disk mode +
  `tools/deploy.sh`); `screenshot.save('/state/x.bmp')` grabs the real frame (~4 s).
  On device always `with open(...)` before renaming a file.
- **Pico** (Pico 2, CircuitPython 10.2.0): `SipNPuff/tools/deploy_pico.sh` run, drive backed
  up to `backups/circuitpy-20261203-170131`, now `output_mode = i2c_target` (was `mouse`);
  boots clean, "I2CTarget: 0x42 on SDA=GP18 SCL=GP19". **Not wired to the badge yet** --
  the owner is soldering the Sip-N-Puff.
- Handoff §12 Q2 (public / licence) open. `mpremote`: `~/.local/share/badgeware-venv/bin/mpremote`.

## ⚠ Power: badge 3V3 and Pico USB — never both at once

The plan is to solder the badge's Qw/ST **3V3** to the Pico later (after development), so
the cap runs from the badge battery. Wired straight to the Pico's 3V3 pin (36), the badge
3V3 and the Pico's USB must **never be connected at the same time**: the Pico's regulator
and the badge's supply would fight and back-feed the badge. Until that solder joint exists,
wire only GP18→SDA, GP19→SCL, GND→GND. The proper fix (badge 3V3 → BAT54 → VSYS, pin 39,
on a JST-SH I2C target connector) is the PCB feature request
https://github.com/mkadie/SipNPuff/issues/1. On badge power the MPX5010DP (5 V from VBUS)
is off; that sensor is being dropped anyway -- the LPS28 does sip and puff.

## Badge controls (as built)

A/C/UP/DOWN aim (hold to speed up) · B = click/throw · A+C pause · UP+DOWN recentre ·
HOME or title QUIT = launcher. Cap: sip or puff = B, double puff = pause. Name entry: UP/DOWN letter,
C next, A back, B save.

## Next (needs the devices on the bench)

1. Once the Sip-N-Puff is soldered: wire IO header pin 2 (GP18)→SDA, pin 3 (GP19)→SCL,
   pin 7→GND to the badge's Qw/ST port (picture: `SipNPuff/docs/wiring_i2c_target_badge.png`) (no 3V3; the Stick shares the bus). Scan I2C0 after `import badgeware`: expect
   0x42 with 0x6A/0x23/0x76/0x51; look for `[bff] cap found at 0x42` on the badge console.
2. Sip/puff to throw, double puff to pause, HEAD aim from the cap's IMU.
3. Gates 3–9 of the handoff §9. HOME-to-launcher and high-score saving still to watch.

## On the Ventuno

Backups of device drives go to `backups/` here (gitignored). The older standalone
checkout `~/dev/claude/SipNPuff` is superseded by `SipNPuff/` here.
