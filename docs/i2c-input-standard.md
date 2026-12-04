# Open Input Report (OIR) over I2C — draft 0.1

*Working name and number: both are open (see §11). Status: **draft for review**, not
yet published or implemented. 2026-12-04.*

## 1. Purpose

OIR lets an **assistive input device** drive any **host** that has an I2C port, with
the least possible integration work on both sides. Examples:

* assistive input devices: a sip-and-puff, a switch box, a head pointer, a chord
  keyboard;
* hosts: a badge, a microcontroller board, a game, a toy.

It does for I2C what USB HID does for USB, but it is small enough to implement in an
afternoon:

* **One plain read.** The host reads 8 bytes from one address. There are no registers
  to set up, no descriptors to parse and no interrupt line.
* **Meaning, not mechanics.** The device reports what the user *means*: UP, DOWN,
  LEFT, RIGHT, SELECT, BACK, HOME, AUX. It does not report what the user's body did
  (sip, puff, head turn). The device does its own mapping, so a host written once
  works with every OIR device.
* **Keyboard equivalence.** Each action has one standard key: arrows, Enter, Escape,
  Home, Tab. Devices that type send standard USB HID key codes, so any UI that a
  keyboard can drive can be driven by OIR.

The key words MUST, SHOULD and MAY are used as in RFC 2119.

## 2. Roles and levels

* **Device:** the I2C *target* (the assistive input).
* **Host:** the I2C *controller* (the thing being controlled).

| level | name | the device provides | example |
|---|---|---|---|
| 1 | **Actions** | the 8 standard actions (§5) | a 2-switch box, sip-and-puff |
| 2 | **Pointer** | Level 1 + X/Y (§6) | head pointer, joystick |
| 3 | **Keys** | Level 1 + typed keys (§7) | chord / scanning keyboard |

Every device MUST serve the 8-byte core report (§4). A host that only understands
Level 1 works with every device.

## 3. Electrical and bus

* **Connector.** The device SHOULD use Qwiic / STEMMA QT / Qw/ST: 4-pin JST-SH,
  pins GND, 3V3, SDA, SCL.
* **Logic and pull-ups.** Logic is 3.3 V. The host provides the pull-ups. The device
  MUST NOT add pull-ups stronger than 10 kΩ, and SHOULD add none.
* **Speed.** The device MUST work at 100 kHz and MAY support 400 kHz. Hosts SHOULD use
  100 kHz with long cables, for example from a head-worn device.
* **Power.** A device powered from the connector's 3V3 MUST state its maximum current.
  A device with its own supply (USB, battery) MUST NOT drive the connector's 3V3 pin:
  leave it open, or feed it in through a diode. *Lesson learned: a Pico's regulator and
  a badge's supply must never meet.*
* **Unpowered device.** It must not hold the bus down. Hosts MUST use a bus timeout and
  carry on without the device.
* **Address.** The default is **0x42**, with alternates 0x43–0x45 selectable on the
  device. This allows up to four OIR devices on one bus. *(Open: 0x42 is also the
  default of u-blox GNSS modules, which are common on Qwiic. See §11.)*

## 4. The core report (8 bytes, every device)

The host performs a plain read of 8 bytes from the device address, with no write
first.

| byte | content |
|---|---|
| 0 | high nibble: report version **2**. Low nibble: **counter**, +1 for every completed read |
| 1 | actions **held** now (bitmask, §5) |
| 2 | actions **pressed** since the last completed read (latched, §5) |
| 3–4 | **X**, int16 little-endian (§6); 0 when there is no pointer |
| 5–6 | **Y**, int16 little-endian (§6); 0 when there is no pointer |
| 7 | flags (below) |

Flags (byte 7):

| bit | meaning |
|---|---|
| 0 | X/Y valid this report |
| 1 | device fault (sensor missing or failed); actions may still work |
| 2 | X/Y are relative (deltas since the last read), not absolute |
| 3 | keys waiting: read 16 bytes to get them (§7) |
| 4 | the device is in a calibration / menu mode: ignore its actions |
| 5–7 | reserved, sent as 0 |

**Rules.**

* **Latching.** A press MUST stay set in byte 2 until a read that includes byte 2
  completes. A read cut short before byte 2 leaves the latches in place. Two presses of
  the same action between two reads collapse into one. That is why hosts poll at
  20 Hz or more.
* **Held.** Byte 1 MUST reflect the current state at the time the read starts.
* **Liveness.** If the counter is unchanged for 25 polls, the host treats the device
  as frozen. A device that NACKs is absent. In either case the host SHOULD fall back to
  its own controls and retry about once a second.
* **Answer at once.** The device MUST have the report ready before the host asks for
  it, and SHOULD NOT clock-stretch for more than 1 ms. *Lesson learned: a device that
  stretched 5–15 ms per read cut a game from about 40 to about 22 fps.*

## 5. The standard actions — and the direction mapping

These are the eight bits of bytes 1 and 2. **This table is the standard mapping.** A
host maps each action to its own controls once, and every OIR device then works with
it.

| bit | action | meaning | keyboard (USB HID usage, page 0x07) | gamepad (W3C standard gamepad) | mouse | Tufty / Badgeware |
|---|---|---|---|---|---|---|
| 0 | **UP** | move / scroll up | Up Arrow `0x52` | d-pad up (12) | wheel up | UP |
| 1 | **DOWN** | move / scroll down | Down Arrow `0x51` | d-pad down (13) | wheel down | DOWN |
| 2 | **LEFT** | move left, previous | Left Arrow `0x50` | d-pad left (14) | — | A |
| 3 | **RIGHT** | move right, next | Right Arrow `0x4F` | d-pad right (15) | — | C |
| 4 | **SELECT** | activate, confirm, fire, jump | Enter `0x28` (alt: Space `0x2C`) | button 0 (bottom face) | left button | B |
| 5 | **BACK** | cancel, close, go up a level | Escape `0x29` | button 1 (right face) | right button | — (host's choice) |
| 6 | **HOME** | leave to the launcher / main menu | Home `0x4A` | button 16 (centre) | — | HOME |
| 7 | **AUX** | second action, pause, toggle | Tab `0x2B` | button 2 (left face) | middle button | — (host's choice) |

**Direction conventions.** These are the same for every device, so "right" always
means right:

* **RIGHT is +X and DOWN is +Y**, in screen coordinates.
* For a head pointer: turning the head to the user's right is RIGHT. Tilting the chin
  down is DOWN.
* For a joystick: pushing it away from the user is UP.
* Directions are **4-way** by default. A device MAY set UP and RIGHT together, for a
  diagonal, only when the user has chosen diagonals.

**Who turns a pointer into directions?** The device SHOULD do it itself, with
hysteresis, so that Level 1 hosts get directions with no extra work. Recommended
defaults: on past 12° (or 40 % of full scale), off below 7°. The host MAY instead
derive its own directions from X/Y (§6) and ignore bits 0–3.

**How the device maps the user's body to actions is the device's business.** It
SHOULD be configurable on the device. The Sip-N-Puff's defaults would be:

* sip → SELECT
* puff → BACK
* head turns → the four directions
* double sip → recentre (handled inside the device, not reported)
* long puff → HOME

## 6. Pointer (Level 2)

* **Absolute** (flag 2 clear): X and Y run from −32767 to +32767 across the device's
  full range. For a head pointer, ±32767 = ±range degrees around the zero pose; the
  range is given in the info block (§8). Values beyond the range are clamped.
* **Relative** (flag 2 set): X and Y are counts since the last completed read, like a
  mouse. They are cleared when byte 6 has been read.
* The signs follow §5: +X is right, +Y is down.
* Flag 0 is set only when this report carries a fresh sample.

## 7. Keys (Level 3) — typed text

A device that types (a chord keyboard, a scanning keyboard) sets flag 3 when keys are
waiting. The host then reads **16 bytes**: the 8-byte core, then this block.

| byte | content |
|---|---|
| 8 | low nibble: number of key events in this report (0–3). Bit 7: keys were lost (the queue overflowed) |
| 9 | HID modifier byte for the events below (bit 0 LCtrl, 1 LShift, 2 LAlt, 3 LGUI, 4–7 right-hand modifiers), exactly as in a USB keyboard report |
| 10–12 | up to 3 key **press** events, HID usage IDs (page 0x07), oldest first; 0 = none |
| 13 | device-specific held bits (for example raw sip / puff), for diagnostics only |
| 14 | device-specific pressed bits (latched), for diagnostics only |
| 15 | CRC-8 (polynomial 0x07, initial value 0) over bytes 0–14 |

* Key events MUST stay queued until a 16-byte read completes, so none are lost between
  polls.
* A device that has nothing to type still answers a 16-byte read. Byte 8 is then 0,
  which gives hosts the diagnostics and the CRC.
* **Why HID usage IDs:** a device that already has a USB keyboard mode can reuse its
  own tables. A host can pass the codes straight to a USB keyboard stack, or map them
  to characters with any standard US layout table.

## 8. Commands and the info block (optional for the host)

The host MAY write one byte. The device MUST ignore commands it does not know.

| byte | effect |
|---|---|
| `I` 0x49 | the next read returns the **info block** below instead of the report |
| `R` 0x52 | recentre the pointer: the current pose becomes 0, 0 |
| `C` 0x43 | clear latched presses and queued keys (for example when the host changes screens) |
| `Z` 0x5A | device-specific re-zero / calibrate |

**Info block** (16 bytes, read once after `I`):

| byte | content |
|---|---|
| 0–2 | `O` `I` `R` |
| 3, 4 | spec major, minor |
| 5 | levels: bit 0 Actions, bit 1 Pointer, bit 2 Keys |
| 6 | the actions this device can produce (bitmask, §5) |
| 7 | pointer range in degrees (head pointer), or 0 |
| 8 | maximum current from the connector's 3V3, in units of 2 mA (0 = self-powered) |
| 9 | spare |
| 10–15 | short device name, ASCII, padded with 0 (for example `SNPUFF`) |

## 9. What a host has to do (the whole integration)

```python
r = i2c.readfrom(0x42, 8)                 # 1. one plain read, 20-100 Hz, bus timeout set
if r[0] >> 4 == 2:                        # 2. an OIR report
    for bit, button in ACTION_TO_MY_BUTTON:   # 3. map the 8 actions once (§5 table)
        if r[2] & (1 << bit): press(button)
        set_held(button, r[1] & (1 << bit))
```

The host SHOULD merge OIR actions into its own controls **in firmware or the
operating system**, below the apps. Then every app, including ones written later,
works with every OIR device. On the Tufty today, this layer is
`badge_apps/lib/capkit.py`, in user space.

## 10. Compatibility with the current Sip-N-Puff report (version 1)

Today's cap serves a version 1 report. It is the same 8-byte shape, but bytes 1 and 2
are device bits (bit 0 SIP, bit 1 PUFF, then double / hold), and it clock-stretches.

* Hosts SHOULD accept version 1 and map SIP → SELECT and PUFF → SELECT, as `capkit`
  and the game do now.
* Moving the cap to version 2 is a firmware option (`i2c_target_protocol = 1 | 2`). It
  changes the contract in both repositories at once (see CLAUDE.md).

## 11. Open decisions (owner)

1. **Name and number.** "Open Input Report" and "draft 0.1" are placeholders.
2. **Where it is published:** its own public repository, with the spec, reference
   drivers and a conformance tester, or inside SipNPuff. The licence also needs
   choosing: something permissive such as CC BY 4.0 for the text and MIT for the code
   would help adoption.
3. **Default address.** Keep 0x42 (no change for the current cap), or pick a block that
   does not clash with u-blox GNSS on Qwiic.
4. **BACK and AUX on hosts without those buttons.** On the Tufty, should BACK be HOME,
   or nothing?
5. **Long puff = HOME.** Should the device own this gesture (as in §5), or the host (as
   `capkit` does today)?

## 12. To make it real

* **Reference device library** (CircuitPython `i2ctarget`, Arduino `Wire`): a
  pre-built report, latches, info block. It should also fix the cap's clock stretching
  (§4).
* **Reference host drivers** (MicroPython, CircuitPython, Arduino): about 50 lines
  each.
* **Conformance tester:** a host script that checks each rule in §4–§8 and prints
  pass / fail. It could run on the badge or the UNO Q.
* **First devices:**
  * the Sip-N-Puff cap (Levels 1–2);
  * the chord_braille keyboard (Level 3), whose chords become HID key events;
  * a two-switch box (Level 1).
