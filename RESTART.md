# RESTART — read this first

## STATE 2026-12-03 — tree set up, nothing on hardware yet

- **This repo created** (`mkadie/Badgeware_Tufty`, private) with both projects as
  branch-tracking submodules.
- **SipNPuff `i2c-target-badge`** (38fdd89): the Pico serves the 8-byte report as an I2C
  target at 0x42 on GP18 / GP19; the MicroPython badge driver
  (`host/micropython/sipnpuff_badge.py`) polls it with a timeout and a frozen-counter
  fallback. 13 desktop tests run both ends against each other. Bit order now matches the
  handoff (bit 0 sip, bit 1 puff). **Not run on the Pico or the badge.**
- **bunnyfeedingfrenzy `badgeware-port`** (7e099b8): only the handoff so far. The port
  itself (handoff §7) has not started.
- **Handoff §12 question 1 is answered:** the cap device is a Raspberry Pi Pico or Pico 2
  (RP2040 / RP2350) running **CircuitPython 10.2.0**, using its `i2ctarget` module
  (SipNPuff `FIRMWARE_NOTES.md`). Question 2 (public by contest day, licence) is open.

## Next

1. Badge on the bench: handoff §6 step 0 (back up, REPL, buttons, I2C scan, IMU, blit
   benchmark, image format). Record results in the handoff.
2. Cap: put the Pico in `output_mode = i2c_target`, wire GP18 → SDA, GP19 → SCL,
   GND → GND, confirm 0x42 shows in the badge's scan and the counter advances.
3. Port gates 1–9 in the handoff §9.

## On the Ventuno (2026-12-02 bench check)

No Pico and no badge were enumerated on the Ventuno's USB. The older standalone
checkout `~/dev/claude/SipNPuff` is superseded by `SipNPuff/` here.
