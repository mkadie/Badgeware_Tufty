> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# Play the badge with the Sip-N-Puff cap

The **Sip-N-Puff** cap holds a breath-pressure sensor (for sip and puff) and an IMU
(BNO08x) that tracks where your head points. Plugged into the badge, it plays every app
that comes with the badge, plus *Bunny Feeding Frenzy*, hands-free:

* turn or tilt your head to steer;
* sip or puff to press the button.

![Cap Setup with the cap connected: a sip held, the head pose as a dot](screenshots/cap_setup_cap.png)

## How it talks to the badge

The badge is the I2C **controller**. The cap's Pico is a **target** at address **0x42**,
and the badge reads an 8-byte report from it 50 to 100 times a second. That report
carries:

* sip and puff, held and pressed (double sip, double puff and long holds as well);
* the head pose, X = turn and Y = nod, each ±30° from the zero pose.

The full format is in the README's [cap ↔ badge link](../README.md#the-cap--badge-link)
section and in `SipNPuff/docs/I2C_TARGET_PROTOCOL.md`.

## 1. Set up the cap

The cap runs the [SipNPuff](https://github.com/mkadie/SipNPuff) firmware from the
`i2c-target-badge` branch. In the cap's `config.txt`:

```ini
output_mode = i2c_target
i2c_target_address = 0x42
i2c_target_sda_pin = GP18
i2c_target_scl_pin = GP19
i2c_target_xy_mode      = absolute
i2c_target_xy_range_deg = 30
```

Pick the head axes so that turning right gives +X and nodding down gives +Y. On the
test cap that took `imu_fusion_x_axis = -yaw` and `imu_fusion_y_axis = -roll`, because
of how its IMU sits. When the cap boots, its log prints the axes it uses
(`Pointing: absolute x=… y=…`).

## 2. Wire it

![Wiring: IO pin 2 (GP18) to badge SDA, pin 3 (GP19) to SCL, pin 7 to GND; 3V3 not connected](screenshots/cap_wiring.png)

| Cap (7-pin IO header) | Badge Qw/ST port |
|---|---|
| pin 2, GP18 | SDA |
| pin 3, GP19 | SCL |
| pin 7, GND | GND |
| pin 6, 3V3 | **leave open** |

The cap has its own power supply, and the pull-ups are on the badge.

**Never connect the badge's 3V3 while the cap's Pico has USB plugged in.** That would
connect the two supplies together.

Other Qw/ST devices can share the bus. With the Multi-Sensor Stick and the Qw/ST Pad
also plugged in, the pad's buttons keep working, and the cap's head pointing takes
priority over the stick's tilt.

## 3. Install the badge software

This is the same install as for the pad:

1. Double-tap **RESET** on the badge to get the `TUFTY` drive.
2. Run:

   ```bash
   badge_apps/tools/deploy_cap_apps.sh --mount /media/$USER/TUFTY
   ```

   ```bash
   bunnyfeedingfrenzy/tools/deploy.sh --mount /media/$USER/TUFTY
   ```

3. Eject the drive and press **RESET**.

The first script also copies the cap's driver, `sipnpuff_badge.py`. Apps that work with
the cap get a **plus** next to their name in the launcher, and a plus also shows beside
the battery while the cap is connected.

## Controls

| On the cap | Launcher and the badge's own apps | Bunny Feeding Frenzy |
|---|---|---|
| Turn head left / right | A / C (left / right) | aims the crosshair (HEAD) |
| Tilt head up / down | UP / DOWN | aims the crosshair (HEAD) |
| Sip or puff | B (open the app, select) | throw; on menus, press the button nearest the crosshair |
| Double sip | recentre: where you point now becomes straight ahead | throw (like a sip) |
| Double puff | no action of its own | pause / resume |
| Puff held 2 s | **HOME**: back to the launcher (not in the launcher itself) | none; leave with QUIT on the title |

A head direction counts as a press past **12°** and lets go under 7°. Held past 0.6 s,
it repeats every 0.3 s.

In the game, the crosshair follows your head directly: ±30° of head movement reaches
the screen edges. To recentre during the game, press UP and DOWN on the badge together.

Some apps behave a little differently with the cap. The full list is in
[`badge_apps/README.md`](../badge_apps/README.md#review-15-of-16-stock-apps-run-on-the-cap--the-launcher-cap-setup-the-game).
For example, Clock doesn't auto-repeat, Hydrate uses long holds for big steps, and
Sketchy Sketch draws diagonals.

## Cap Setup

Open **Cap Setup** from the launcher. Tilt your head up and down to pick a line, turn it
left or right to change the value, and sip to toggle:

| Line | What it does |
|---|---|
| Cap | Cap on/off for every app (it always works inside Cap Setup, so you can turn it back on) |
| Head | Head steering on/off; sip and puff keep working |
| Turn | How far you turn before it counts: 6–24° |
| Flip L/R, Flip U/D | Reverse a direction |
| Repeat | off / slow / med / fast |
| Exit puff | How long a puff must last to go HOME: off, 1–4 s |
| Recentre | Sip here to make the current pose the zero |

The live view shows your head pose as a dot against the threshold lines, with SIP and
PUFF lighting up as you use them. A long puff leaves Cap Setup.

## When something's wrong

| Problem | Fix |
|---|---|
| The launcher shows no plus by the battery | The cap isn't answering. Check the three wires and that the cap is in `i2c_target` mode |
| Turning right moves left | Cap Setup → **Flip L/R**, or swap the axis sign in the cap's `config.txt` |
| The pointer drifts | Double sip to recentre (in the game, press UP and DOWN together) |
| The game shows `cap lost` now and then | A long or loose cable. The game keeps running on the badge's buttons and picks the cap up again by itself |

## Status

These have been tested on hardware: head steering and sip in the launcher and the apps,
and Bunny Feeding Frenzy with HEAD aim and sip to throw. Still to check: the long-puff
HOME in a stock app.
