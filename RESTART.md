# RESTART — read this first

## STATE 2026-12-03 (evening) — the game runs on the badge; Pico not yet installed

- **Badge:** firmware `bw-1.29.0`. Drive backed up to `backups/tufty-20261203-163016`.
  Bunny Feeding Frenzy installed in `apps/bunny_feeding_frenzy`, launches from the menu,
  and the owner confirmed it looks right (2026-12-03). Measured at 320x240: title 29 fps,
  play 44 fps. Step-0 results are in the handoff §6.
- **Bug found on hardware and fixed** (bunnyfeedingfrenzy f1b7ba1): `badge.mode()` replaces
  the `screen` builtin, so the backend must read `screen` after the mode switch.
  `/system` is read-only over mpremote: install by disk mode (double-tap RESET) +
  `tools/deploy.sh`. `screenshot.save('/state/x.bmp')` grabs the real frame (~4 s).
- **Not checked yet:** tilt (no Multi-Sensor Stick plugged in: I2C0 scan shows only
  0x51), the cap link, HOME back to the launcher, high-score saving on the badge.
- **SipNPuff `i2c-target-badge`** (75701f5): `tools/deploy_pico.sh` ready. **Not run on
  the Pico yet.**
- Handoff §12 Q2 (public / licence) open. `mpremote` is at
  `~/.local/share/badgeware-venv/bin/mpremote`.

## Badge controls (as built)

A/C/UP/DOWN aim (hold to speed up) · B = click/throw · A+C pause · UP+DOWN recentre ·
HOME = launcher. Cap: sip or puff = B, double puff = pause. Name entry: UP/DOWN letter,
C next, A back, B save.

## Next (needs the devices on the bench)

1. Pico: plug into USB, `SipNPuff/tools/deploy_pico.sh` (backs up CIRCUITPY first);
   wire GP18→SDA, GP19→SCL, GND→GND to the badge's Qw/ST port (no 3V3); look for 0x42
   in the badge's I2C0 scan and `[bff] cap found at 0x42` on the badge console.
2. Plug in the Multi-Sensor Stick; check 0x6A in the scan and the tilt axes.
3. Gates 3–9 of the handoff §9.

## On the Ventuno

Backups of device drives go to `backups/` here (gitignored). The older standalone
checkout `~/dev/claude/SipNPuff` is superseded by `SipNPuff/` here.
