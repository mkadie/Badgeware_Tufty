> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# Play the badge with a button pad and a head-tilt sensor

This setup needs no sip-and-puff device. A **Qw/ST Pad** gives you 10 buttons, and a
**Multi-Sensor Stick** worn on a cap turns head tilt into arrow presses. Every app that
comes with the badge works this way, and so does *Bunny Feeding Frenzy*.

![Cap Setup with the pad and stick: the dot shows the head pose](screenshots/cap_setup_pad.png)

## What you need

| Part | Notes |
|---|---|
| Pimoroni **Badgeware Tufty 2350** | firmware `bw-1.29.0` (what this was built on) |
| Pimoroni **Multi-Sensor Stick** | its accelerometer (LSM6DS3, I2C 0x6A) measures head tilt |
| Pimoroni **Qw/ST Pad** | 10 buttons: two direction pads (D-pad and X/Y/A/B), + and − |
| 2 Qw/ST (Qwiic / STEMMA QT) cables | badge → stick, stick → pad |
| A cap, optional | the printed boom and stick bay are in [`cap_mount/`](../cap_mount/) |

## 1. Plug it together

Run one chain from the badge: **badge Qw/ST socket → stick → pad**. The pad goes in the
stick's second socket.

The pad must answer at **0x21**, its default, or 0x25 or 0x27 (set by its address
jumpers). Don't use 0x23, because the stick's light sensor already answers there.

## 2. Wear the stick

The stick works in any position where **its long side runs left to right**:

* **Hanging in front of your eyes** from the cap brim, board upright and facing you.
  Tested on the badge, and the directions came out right without any flip.
* **Flat on the brim**, which is how the stick was first measured.
* **In the stick bay** on top of the badge, from the cap mount's print set. Not tested yet.

The software works out which way is up when you recentre, so you don't need to set the
mounting anywhere.

## 3. Install the software

1. Double-tap **RESET** on the badge. It shows up on the computer as a drive called `TUFTY`.
2. From this repository, run:

   ```bash
   badge_apps/tools/deploy_cap_apps.sh --mount /media/$USER/TUFTY
   ```

   ```bash
   bunnyfeedingfrenzy/tools/deploy.sh --mount /media/$USER/TUFTY
   ```

3. Eject the drive and press **RESET** once.

The first script backs up every stock file it replaces under `backups/`. Running it
with `--restore <that folder>` puts the stock files back.

## 4. First use: set the rest pose

Sit with your head level and **hold − for 1.5 s**. That pose becomes the centre. It's
saved, so every app uses it until you recentre again.

## Controls

| On the pad | Launcher (menu) | Apps that came with the badge | Bunny Feeding Frenzy |
|---|---|---|---|
| D-pad, or X/Y/A/B by position | move | arrow buttons (UP, DOWN, A = left, C = right) | aim; in menus, move a yellow frame between buttons |
| **+** | open the app | B | throw; in menus, press the framed button |
| **−** | (nothing) | B | throw; in menus, a short press goes back |
| − held 1.5 s | recentre | recentre | recentre |
| + and − held 3 s | (nothing, the launcher is home) | **HOME**: back to the launcher | (just throws; leave by QUIT, or − on the title) |
| head tilt: left/right, nod up/down | move | arrow buttons | aims the crosshair (TILT) |

The face buttons count **by position**: top = up, bottom = down, left = left,
right = right. The software assumes X is on top, B at the bottom, Y on the left and A on
the right. That layout hasn't been checked on a real pad yet.

Some useful details:

* **The stick only steers while the pad is plugged in and no cap is.** A stick lying on
  the desk can't wander the menu, and when the Sip-N-Puff cap is connected its own head
  sensor takes over.
* **Buttons already held when an app starts are ignored until you let go,** so the + that
  opened an app doesn't also press B inside it.
* A head tilt counts as a press past **12°** and lets go under 7°. Held past 0.6 s, it
  repeats every 0.3 s. Both can be changed in Cap Setup.

## Cap Setup (settings for every app)

Cap Setup is an app in the launcher; its icon has a plus. Move with up/down, change a
value with left/right or **+**:

| Line | What it does |
|---|---|
| Pad | Pad on/off for every app |
| Stick tilt | Head tilt on/off (the pad keeps working) |
| Turn | How far you tilt before it counts: 6–24° |
| Flip L/R, Flip U/D | Reverse a direction if your mounting comes out backwards |
| Repeat | Auto-repeat while you hold a tilt: off / slow / med / fast |
| Recentre | Press + here, or hold − anywhere |

The top-right corner shows what it found: **pad + stick**, **pad, no stick**,
**cap connected** or **no cap or pad**. The box on the right shows your head pose as a
dot; the grey lines mark the press threshold. Underneath, it lists the buttons being
pressed and the pad keys held.

## When something's wrong

| Problem | Fix |
|---|---|
| Tilting right moves left in the apps | Cap Setup → **Flip L/R** (or Flip U/D) |
| Tilting right moves left in Bunny Feeding Frenzy | the game has its own flip: **Settings → AIM FLIP → FLIP L/R** (in TILT mode it changes the tilt only) |
| The menu drifts on its own | Recentre: hold − for 1.5 s with your head level |
| Cap Setup says "pad, no stick" | check the cable between the badge and the stick |
| Cap Setup says "no cap or pad" | check the pad's cable and its address (0x21 / 0x25 / 0x27) |
| An app needs WiFi ("Edit secrets.py…") | that's the badge's own message: put your WiFi details in `secrets.py` in disk mode |

## Not checked on hardware yet

* The X/Y/A/B positions (assumed X top, B bottom, Y left, A right).
* The stick seated in the stick bay.
* The pad's LED 1, which should light while it's connected.
* The 3 s + and − HOME hold inside a stock app.
