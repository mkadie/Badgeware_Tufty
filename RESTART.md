# RESTART — read this first

## STATE 2026-12-09 — Printables write-up and upload folder

- Write-up: `cap_mount/docs/printables_listing.md` (title, summary, description, photo
  order, tags); `cap_mount/tools/listing_html.py` turns the description into
  `printables_description.html` for pasting. Upload folder (outside git):
  `~/dev/claude/print_sets/printables_upload/` (17 STL, 20 STEP, 2 PDFs, 10 images).
- Owner's photos in `docs/photos/` (metadata stripped: one had GPS). README has a public
  front page.
- Self-tap hole credited to Thomas Sanladerer (Made with Layers) in selftap.py, the mount
  README, HANDOFF and the listing.
- Badgeware_Tufty and bunnyfeedingfrenzy made **PUBLIC** on the owner's word (2026-12-09),
  under PolyForm Noncommercial 1.0.0 (LICENSE.md + NOTICE.md; Pimoroni's stock apps in
  badge_apps/apps stay MIT). The game's licence is on `badgeware-port` only, not its main.
  The standards repo stays private (only its name shows in .gitmodules).
- Open: PR #6 to merge (front page, photos, licence reach main only then); the badge link
  lives on SipNPuff's `i2c-target-badge` branch, not its main; YouTube link to add.

## STATE 2026-12-09 — cap mount: pitch and tilt screws longer, with nuts (owner's assembly notes)

- After assembling the mount, the owner asked for: pitch M3 × 20 → **M3 × 30 + M3 nut**, tilt
  M3 × 30 → **M3 × 35 (or × 40) + M3 nut**. Both screws now pass right through the self-tap hole
  in the right ear / prong, and the nut goes on the end. Model (`boom_assembly.py` `nut_x`), both
  assembly PDFs (steps 2 and 4, and step 6's labels), README, Printables listing, HANDOFF and
  `print_sets/cap_mount_8c54545/PRINT_SHEET.md` updated. No printed part changed.

## STATE 2026-12-09 — player guides with screenshots; BFF advanced bunnies on by default

- `docs/bunny_feeding_frenzy.md`, `docs/pad_and_stick.md`, `docs/sipnpuff_cap.md`, linked
  from README.md; screenshots in `docs/screenshots/` from `bunnyfeedingfrenzy/tools/doc_shots.py`
  and `badge_apps/tools/cap_setup_shot.py` (simulated: real game art, stand-in font).
- Game d0e1d2d: ADVANCED_BUNNIES on by default on the badge (one-time switch-on for older
  badge settings files). **Not deployed to the badge yet.**

## STATE 2026-12-08 (evening) — Qw/ST Pad + Multi-Sensor Stick input, WORKS on the badge

- Owner asked for a variant without the cap: **Qw/ST Pad (10 buttons) + Multi-Sensor
  Stick**, tilt as with the cap. Either direction pad navigates (face buttons by
  position), + selects, − held recentres the IMU; in Bunny Feeding Frenzy + and − throw;
  in other apps the directions are the arrows and + / − are B. Added without being asked:
  + and − held 3 s = HOME (like the long puff), off in the launcher and in BFF (both throw;
  the 1 s chord reset the badge mid-app on 2026-12-08).
- Code: `badge_apps/lib/qwstpad_badge.py` (driver, 0x21/0x25/0x27; 0x23 is the stick's
  light sensor), `badge_apps/lib/stick_tilt.py` (tilt flat or standing in the bay),
  capkit 1.1 (pad + stick sources), Cap Setup (Pad / Stick tilt items, live pad view),
  launcher plus also for a pad. Game (bunnyfeedingfrenzy badgeware-port): pad in
  `backend_badge.py`, `MODE_PAD` = TILT in config, bay-mount maths in `aim_imu.py`,
  `tools/pad_sim.py`. Deploy copies the two new lib files (both scripts).
- Tested without hardware: badge_apps pytest 37, capkit + pad + stick on unix MicroPython,
  launcher/Cap Setup smoke, game MicroPython smoke, badge_sim tour, pad_sim, desktop start.
- **On hardware (owner, 2026-12-08 18:30):** d-pad menu, + launches, − held recentres,
  head tilt right way with NO flips (stick hanging vertically from the brim in front of
  the eyes, PCB facing the eye, long side left-right, connectors left/right), BFF plays
  ("game works") at 41 fps mean (23–44; the cap path ran ~22). + and − held 1 s reset the
  badge mid-app -> fixed (3857170 / 51d0cf3) and redeployed.
- **Then (owner):** tilt L/R was reversed in BFF only, and its menus were unreachable by
  pad. Fixed in 638bcaa: BFF menus step a yellow frame by d-pad, + picks, short − goes
  back (− on the title leaves the game), hints say +; AIM FLIP now has a TILT pair and a
  HEAD pair (the old shared flip, likely set for the cap, stays with HEAD). If tilt is
  still reversed: Settings -> FLIP L/R (shows the tilt pair in TILT mode).
  **Deployed and owner-confirmed "all works" 2026-12-08** (menus, tilt, − back).
- **Still unchecked:** ABXY positions, the stick in the bay itself, LED 1, the 3 s HOME
  chord in a stock app. Deploy: double-tap RESET, `badge_apps/tools/deploy_cap_apps.sh --mount
  /media/arduino/TUFTY` and `bunnyfeedingfrenzy/tools/deploy.sh --mount ...`, eject, RESET.

## STATE 2026-12-08 — cap mount added (`cap_mount/`)

- The printed cap-brim HUD mount is in `cap_mount/`; `cap_mount/HANDOFF.md` has its state, rebuild steps and open items (print/fit, 2 videos, Printables upload by 2026-12-08).

## STATE 2026-12-05 (bench, 04:20–04:55 UTC) — cap apps work by head + sip; three fixes

- **Owner checks passed:** plus marks all there; head moves the menu; sip opened Clock;
  after the fixes below both head directions are right and 2x sensitivity "feels right".
  Game: `[bff] cap found at 0x42` (game's driver copy finds the cap too), 20–29 fps.
- **Cap axes fixed (SipNPuff 4e2083a, on the Pico 04:43):** both directions were reversed
  and a nod barely moved Y. The cap's config.txt has `imu_fusion_x_axis = -yaw`,
  `imu_fusion_y_axis = -roll` (tuned on the unmerged `rubber_chicken` branch, a667505) but
  i2c-target-badge ignored them (absolute pose = +yaw / pitch). Now honoured; boot log
  prints `Pointing: absolute x=-yaw y=-roll`. Old cap files: `backups/cap-src-20261205-044342`.
- **Sensitivity:** cap `i2c_target_xy_range_deg = 15` (was 30; device config only, repo
  default still 30) → 2x in the game and the menu. capkit still assumes 30
  (`xy_range_deg`), so its degrees (Cap Setup live view, `on_deg`) read 2x the real angle.
  Follow-up: capkit should learn the range from the cap.
- **Zero pose matters:** the cap zeroes at boot. Hard-resetting it off the head made every
  read "turned far right" and the menu froze: capkit waits for a neutral read before
  arming and, unarmed, ignores the double-sip recentre (deadlock). Workaround used: cap
  on, look at the badge, then hard-reset the Pico. **Fix 80255c5** (capkit): head still
  off-centre 2 s after app start → recentre, arm on the next neutral read. NOT yet on the
  badge (copies on the next double-tap; waiter script was running).
- **Game (a886e91, deployed 04:49):** aims by HEAD by default while the cap is connected
  (`mode_cap` setting, separate from the no-cap `mode`). Not yet seen on hardware.
- Open: game drop-outs `cap lost (errors N)` ×5 in ~20 min while playing (outright read
  failures, not frozen; maybe cable movement); leaving the game with HOME took 59–83 s to
  come back (an app launch takes ~2 s). Checks left: a few apps, long-puff HOME, Cap Setup.

## STATE 2026-12-04 (bench, 20:30) — scan DEPLOYED; capkit fixed; cap found at 0x42 AND 0x64

- Deployed the 0x64–0x67 scan (capkit, cap apps, game; both driver copies have `ADDRS`).
- **First run showed a capkit bug:** every cap app printed `[capkit] not loaded: 'module'
  object has no attribute 'badge'`. Badgeware does `builtins.badge = Badge()`; on
  MicroPython that lands in the builtins *override dict*, which a bare name sees but
  `getattr(builtins, name)` does not. The same lookup made `BUTTON_*` fall back to strings
  (head turns would have pressed nothing). Fixed in a6e286c (`eval(name, {})`); the unix
  smoke test now lets `install()` find the badge and uses non-string button values (the
  old capkit fails it with the badge's exact error). Redeployed 20:31.
- After the fix: no load error; console shows `[capkit] cap lost` / `[capkit] cap found at
  0x42` across a Pico replug, so the scan finds today's cap. (A `cap found` printed in the
  first second after boot can be missed by a logger that opens the port late.)
- Logger used: a read-only pyserial reader (scratchpad `badge_log.py`; opens the Tufty's
  by-id port, never writes). The smoke test needs a FULL badge backup as its 2nd argument
  (`backups/tufty-20261204-121809`), not a `stock-before-cap-*` one (no `menu/ui.py`).
- **Block address verified (21:28):** set the cap's `i2c_target_address = 0x64` (config.txt
  line 393; CircuitPython auto-reloads, cap printed `I2CTarget: 0x64 on SDA=GP18 SCL=GP19`)
  → badge `cap lost` then `cap found at 0x64`. Put back to 0x42 (report v1 belongs at 0x42;
  config identical to `backups/cap-config-20261204-212821.txt`) → `cap found at 0x42`.
  No badge reset needed either way: capkit retries once a second.
- **Cap quirk (21:29–21:32), cause unknown:** after the soft reloads that changed the
  address (0x42→0x64→0x42; editing config.txt auto-reloads, possibly twice because of the
  temp-file write), the badge kept flapping `cap lost` / `cap found at 0x66` while the cap
  printed `I2CTarget: 0x42` and its uptime kept counting. A **hard reset** of the Pico
  (REPL `microcontroller.reset()`, or replug) → `cap found at 0x42`, nothing at 0x66; a plain
  Ctrl-D soft reload at an unchanged address → `cap found at 0x42` too. So it was the cap
  answering at the wrong address, not another chip. To change the cap's address, edit
  config.txt and then **hard-reset the Pico**. Worth a look in the cap firmware
  (`i2c_target_output.py`: deinit/reset the I2C peripheral before I2CTarget) and for
  OIR-I2C §3 (a device must apply a new address cleanly, or ask for a power cycle).
- Still to do on hardware: the morning cap-app checks (plus marks, menu by head and sip,
  apps, long-puff HOME, Cap Setup); play-test of 4749d21.

## STATE 2026-12-04 (night) — hosts look for the cap at 0x64–0x67 too (deployed 20:30, see above)

- Driver `sipnpuff_badge.py` 1.1 (SipNPuff 63becdc): with no address it reads 0x64,
  0x65, 0x66, 0x67, then 0x42, only while nothing answers; keeps the finding read as
  the report. capkit (`addr: None`) and the game (`CapLink()`) use it. Tests: SipNPuff
  17, capkit 18, unix MicroPython capkit + smoke + driver, desktop game starts.
- **Not on the badge yet**: needs disk mode, `badge_apps/tools/deploy_cap_apps.sh` and
  the game's `tools/deploy.sh` (both copy the driver). The cap itself is unchanged
  (0x42, report v1); setting its `i2c_target_address` to 0x64 should now also work.

## STATE 2026-12-04 (late) — address block proposed, Tufty input reported

- **Address proposal** (`Standards-For-Assistive-Devices/standards/I2C-ADDRESSES.md`):
  block **0x64–0x67**, default 0x64 (only alternates live there on hobby buses), hardware
  choice of the four, a soft-coded `A` command (unlock, inverse, CRC-8, armed for 10 s
  or while the user holds an input, stored in NV, jumper / hold forces default),
  address shown at power-up, `U` unique ID reserved for automatic assignment. 0x42–0x45
  dropped (0x44 = SHT4x / Modulino Thermo); 0x42 stays for the cap's v1 report until it
  moves to v2. **Block DECIDED by the owner** (2026-12-04); command details still draft.
- **Tufty input, from Pimoroni's docs:** buttons via `pressed/released/held/changed`
  per frame, no fixed meanings (examples disagree); the STEM-kit **Qw/ST Pad** (TCA9555
  at 0x21/23/25/27, d-pad, A/B/X/Y, +/−) is the documented add-on input. Reported in
  `docs/related-standards.md`; the good parts went into OIR §9 and INTERFACES §6b
  (Qw/ST Pad emulation candidate) and MAPPING §5.1. Gap: the tutorial's
  `qwstpad.Gamepadhelper()` is not in the public firmware -- check on bw-1.29.0.
- **Name decided:** the family is the **Open Input Electronic Signaling Standards**
  (repo name unchanged; OIR stays the I2C wire format's name).
- BACK/AUX and long-puff-HOME owner are now low-priority research items (issue #8).
- **Description + matching proposed** (`standards/DESCRIPTOR.md`): the OIR info block
  is the 16-byte core description; optional full description as skippable records
  (name, profiles, gesture labels like "sip", pointer, feedback, IDs) via `D` + offset on
  I2C, HID feature reports, serial `?`; hosts match by capability profile (one switch …
  full, pointer, keys), never by name. Awaiting owner review.

## STATE 2026-12-04 (afternoon) — Standards For Assistive Devices started

- New repo **mkadie/Standards-For-Assistive-Devices** (PRIVATE until the owner says
  public), a submodule here at `Standards-For-Assistive-Devices/` (branch `main`).
  It holds:
  * `standards/OIR-I2C.md`: the Open Input Report draft 0.1, moved out of `docs/`;
  * `docs/related-standards.md`: a survey of USB HID, HID-over-I2C, 3.5 mm switch,
    XAC, W3C gamepad, Seesaw, ISO 13066, switch access, and the MMC OpenAT
    joysticks / LipSync.
- Its work plan is issues #1–#6 there: survey, gather from every repo, review into
  draft 0.2, update all repos, owner decisions (#5), reference drivers + tester.
  "XDA" (owner's word) is not found: ask (#1).
- SipNPuff `i2c-target-badge` has `docs/STANDARDS.md` (rule-by-rule compliance; the cap
  is v1, not yet OIR v2), linked from its README and protocol doc. SipNPuff issues: #2
  (put the standards note in every Sip-N-Puff repo), #3 (feature: a lower-cost joystick
  like the Makers Making Change OpenAT Joysticks, about $75 in materials).
- `docs/standard-test-devices.md` lists I2C as the third standard interface.
- Owner decisions (2026-12-04 evening): stays **private** until a quick review, then goes
  public **together with the push / merge of all affected repos**. "XDA" = **XAC**.
  Licence for the text = **CC BY-SA 4.0** (`LICENSE.md`). Gamepads added by position
  (south / east / west / north), with IP notes and questions for a lawyer in
  `docs/gamepads-and-ip.md` (issue #7). Open: patent pledge (CC BY-SA does not cover
  patents), code licence, address, BACK/AUX, HOME owner (#5).
- Later (2026-12-04 night): two core documents in the standards repo:
  * `standards/INTERFACES.md`: how devices connect;
  * `standards/MAPPING.md`: what each input means. **USB HID usages are the baseline**,
    with crosswalks to OS key codes, gamepads by position, the XAC, and console labels.
    Restricted systems are mapped for reference only.

  `PATENTS.md` holds the royalty-free contributor pledge, with a note on international
  law. OIR-I2C.md now defers to MAPPING. IP reasoning is in `docs/ip-notes.md`.
  Still open: the code licence, the default address, BACK/AUX, and who owns HOME.

## STATE 2026-12-04 (morning) — stock apps on the cap: DEPLOYED 12:18, not yet seen running

- Owner asked (before work): make the stock badge apps usable with the cap + sip, with a
  config option, and mark cap-ready ones with a plus. Done off-badge in `badge_apps/`
  (README there has the per-app review table): all 15 stock apps that take input run on
  the cap through one layer, `badge_apps/lib/capkit.py` (head L/R/U/D = A/C/UP/DOWN,
  sip/puff = B, double sip = recentre, puff held 2 s = HOME); Mass Storage is the one
  left out (nothing to control). New **Cap Setup** app = the config (cap on/off, head
  on/off, turn angle, flips, repeat, exit-puff time, live view). The launcher is patched:
  cap navigation, a plus on each app with a `cap.json`, a plus by the battery while the
  cap is connected. Mock-up: `badge_apps/launcher_mockup.png` (PIL, not a screenshot).
- Tested without hardware: 17 pytest cases, capkit on unix MicroPython, every patched
  file compiles, Cap Setup + launcher smoke-run with a fake cap (sip launches, 16 plus
  marks). bunnyfeedingfrenzy f35554c ships `cap.json` (marker only).
- **Deployed 12:18** (badge was in disk mode since 05:58): full drive backup
  `backups/tufty-20261204-121809`, stock files `backups/stock-before-cap-20261204-121812`,
  game re-deployed for its marker; files verified byte for byte, drive ejected. **Needs
  RESET**, then the hardware checks below.
- (How it was deployed:) double-tap RESET, `badge_apps/tools/deploy_cap_apps.sh --mount
  /media/arduino/TUFTY` (backs up the stock files to `backups/stock-before-cap-*`;
  `--restore <dir>` undoes), and the game's `tools/deploy.sh --mount ...` for its marker;
  eject, RESET. Then check: the plus marks, the menu by head + sip, a few apps, long-puff
  HOME, Cap Setup. Unverified assumptions listed at the end of `badge_apps/README.md`
  (badge.ticks per frame, pressed() container, Sense re-clocking the bus).
- Still open from last night: play-test of the drop-out fix 4749d21 (below).

## STATE 2026-12-03 (night) — Sip-N-Puff link WORKS: owner throws carrots by sip/puff

- **Cap wired and working on hardware (21:40):** IO header pin 2 (GP18)→SDA, pin 3
  (GP19)→SCL, pin 7→GND, no 3V3; Pico on its own USB. Badge console: `[bff] cap found at
  0x42`; the owner throws carrots with sip/puff. Picture:
  `SipNPuff/docs/wiring_i2c_target_badge.png`.
- **Drop-outs:** the cap missed ~1 poll in 80 (Pico busy with sensors / screen / log
  line), and one miss dropped the link for 1 s (19 "cap lost" in 2 min). Fixed in
  bunnyfeedingfrenzy 4749d21 (lost only after 8 misses in a row; presses stay latched on
  the Pico) -- **deployed to the badge 22:06, NOT yet play-tested** (owner went to bed).
  Play fps with the cap fell to ~22 (40 at start of the run) -- measure after the fix;
  each poll may wait out a Pico clock-stretch.
- **USB lessons (cost an hour):** the badge has a battery, so replugging USB does NOT
  restart it, and a wedged badge (enumerates badly: -71 / -110 / "not accepting address",
  or ignores Ctrl-C) survived RESET too -- only a **full power-off (USB and battery out)**
  cleared it. The small hub `1-4.1` (Bridgesil) also dropped devices; use the 1-4.x ports.
  Bench: badge 1-4.1.2 at the end, Pico 1-4.3. Avoid mpremote `exec` while the launcher
  runs: twice it was followed by a wedged badge (cause unproven). To watch the game,
  read the console only (read-only logger; nothing written to the port).
- Unproven still: HEAD aim from the cap's IMU, double puff = pause, gates 3-9.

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
C next, A back, B save. Qw/ST Pad: either direction pad = arrows, + or − = B, − held = recentre,
+ and − held 3 s = HOME in the other apps (in the game they just throw).
In BFF's menus: d-pad steps, + picks, − back (title: leave the game).

## Next (needs the devices on the bench)

0. Scan, axes and sensitivity done (2026-12-05 04:55). Left: deploy capkit 80255c5 (double-tap,
   `badge_apps/tools/deploy_cap_apps.sh --mount /media/arduino/TUFTY`), then check a few apps,
   long-puff HOME, Cap Setup; see the game start in HEAD aim; look at the slow return from
   the game and the play-time drop-outs.
1. Play-test the deployed 4749d21: reset, launch, a few minutes of sip/puff (+ double puff,
   HEAD aim) while a read-only logger records the console -- expect no "cap lost";
   compare fps with the ~22 seen before the fix. (Done: wired IO pin 2 (GP18)→SDA, pin 3 (GP19)→SCL,
   pin 7→GND; picture `SipNPuff/docs/wiring_i2c_target_badge.png`) (no 3V3; the Stick shares the bus). Scan I2C0 after `import badgeware`: expect
   0x42 with 0x6A/0x23/0x76/0x51; look for `[bff] cap found at 0x42` on the badge console.
2. Sip/puff to throw, double puff to pause, HEAD aim from the cap's IMU.
3. Gates 3–9 of the handoff §9. HOME-to-launcher and high-score saving still to watch.

## On the Ventuno

Backups of device drives go to `backups/` here (gitignored). The older standalone
checkout `~/dev/claude/SipNPuff` is superseded by `SipNPuff/` here.
