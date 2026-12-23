# Badgeware_Tufty: a hands-free Tufty 2350 for the Sip-N-Puff

![Wearing the cap HUD: the Tufty 2350 hangs in front of the eyes, a Qw/ST Pad in hand](docs/photos/front_view_wearing.jpg)

A **Pimoroni Tufty 2350** worn on a baseball cap, at reading distance in front of your
eyes, and played without hands:

* with my open-source **[Sip-N-Puff](https://github.com/mkadie/SipNPuff)**: head
  movement steers, sip and puff press. The badge becomes the Sip-N-Puff's screen and game
  console over its Qw/ST (I2C) port;
* or with a **Multi-Sensor Stick** for head tilt and a strap-on **Qw/ST Pad** for buttons;
* or with the badge's own buttons, as always.

It comes with *Bunny Feeding Frenzy*, an input-device trainer, and makes the badge's own
apps work with the cap and the pad. The 3D printed **cap boom** holds the badge about
35 cm from your eyes and prints without supports.

## Licensing

The cap mount hardware and the badge software here are open source under MIT ([hardware](LICENSE-HARDWARE.txt),
[software](LICENSE)). The *Bunny Feeding Frenzy* game is a separate project and is not open source: it is free for
noncommercial use. [NOTICE.md](NOTICE.md) lists each folder and the third-party parts.

By **TSSFAA** (T-Rex Successful, Slightly Famous, Autistic Adult): <https://tssfaa.com>.
Entered in the Printables contest
[Pimoroni Badgeware Cyberdecks](https://www.printables.com/contest/536-pimoroni-badgeware-cyberdecks).
Video: coming soon.

| | | |
|---|---|---|
| ![What the wearer sees: Bunny Feeding Frenzy's game-over screen on the badge](docs/photos/wearer_view_game_over.jpg) | ![Side view: the boom from the brim to the badge](docs/photos/side_view_wearing.jpg) | ![The mount on the cap, held out, the pad hanging below](docs/photos/cap_mount_held_out.jpg) |
| what the wearer sees | the boom from the side | the whole mount |

## Guides

| | |
|---|---|
| [**How to play Bunny Feeding Frenzy**](docs/bunny_feeding_frenzy.md): rules, advanced bunnies and clouds, controls for every input, settings | ![Bunny Feeding Frenzy on the badge](docs/screenshots/bff_play.png) |
| [**Button pad + head tilt**](docs/pad_and_stick.md): Qw/ST Pad and Multi-Sensor Stick, no sip-and-puff needed | ![Cap Setup with the pad and stick](docs/screenshots/cap_setup_pad.png) |
| [**Sip-N-Puff cap**](docs/sipnpuff_cap.md): breath and head pointing over I2C, wiring, cap settings | ![Cap Setup with the cap](docs/screenshots/cap_setup_cap.png) |
| [**Print and build the cap mount**](cap_mount/docs/README.md): parts, print settings, hardware; step-by-step PDFs for the [zip-tie](cap_mount/docs/assembly_guide_zip_ties.pdf) and [screw-on](cap_mount/docs/assembly_guide_screws.pdf) versions | ![The boom, side view and exploded](cap_mount/docs/boom_assembly.png) |

The Printables write-up is in [`cap_mount/docs/printables_listing.md`](cap_mount/docs/printables_listing.md).

The developer notes start below.

## Contest

Printables "Pimoroni Badgeware Cyberdecks":
<https://www.printables.com/contest/536-pimoroni-badgeware-cyberdecks>. **Entries close
2026-12-09 23:59 UTC** (15:59 Pacific).

## Layout

| path | what | branch |
|---|---|---|
| `bunnyfeedingfrenzy/` | the game ([mkadie/bunnyfeedingfrenzy](https://github.com/mkadie/bunnyfeedingfrenzy)); the badge port lives on its branch. **Start with `claude_tufty_handoff.md` there.** | `badgeware-port` |
| `SipNPuff/` | the cap device firmware ([mkadie/SipNPuff](https://github.com/mkadie/SipNPuff)): `output_mode = i2c_target` serves the 8-byte report; `host/micropython/sipnpuff_badge.py` is the badge's driver | `i2c-target-badge` |
| `badge_apps/` | the badge's stock apps made cap-ready (`capkit`, plus marks, Cap Setup) | |
| `Standards-For-Assistive-Devices/` | **the standards** ([mkadie/Standards-For-Assistive-Devices](https://github.com/mkadie/Standards-For-Assistive-Devices), private draft): OIR over I2C (actions, direction mapping, keys), survey of existing standards | `main` |
| `docs/standard-test-devices.md` | **why**: standard, affordable devices as test beds for assistive input | |
| `cap_mount/` | the printed cap-brim HUD mount (boom, cradle, accessories): CadQuery scripts, STL, STEP, docs. **Start with `cap_mount/HANDOFF.md`.** | |
| `RESTART.md` | where things stand, what is next | |
| `CLAUDE.md` | rules for working in this tree | |

Both projects are **git submodules** that track their branch (`.gitmodules`). Neither
branch is ever merged into its project's `main` without the owner's say-so.

## Get it

```bash
git clone --recurse-submodules https://github.com/mkadie/Badgeware_Tufty
cd Badgeware_Tufty
git submodule foreach 'git checkout "$(git config -f $toplevel/.gitmodules submodule.$name.branch)"'
```

The last line puts each submodule on its branch instead of a detached commit, so you can
commit there.

## Work in it

Changes to the game or the cap firmware are commits **in the submodule, on its branch**,
pushed to that project. The top level then records the new commit:

```bash
cd SipNPuff            # or bunnyfeedingfrenzy
git commit -am "..." && git push
cd ..
git add SipNPuff && git commit -m "Bump SipNPuff" && git push
```

Pull everyone's latest branch tips:

```bash
git pull && git submodule update --remote --merge
```

## The cap ↔ badge link

The badge is the I2C **controller**; the Sip-N-Puff is the **target** at **0x42** and the
badge polls one fixed **8-byte report** at 50–100 Hz, 100 kHz:

| byte | content |
|---|---|
| 0 | protocol version (high nibble) · rolling counter (low nibble) |
| 1 | buttons held: **bit 0 sip, bit 1 puff**, 2 double sip, 3 double puff, 4 sip hold, 5 puff hold |
| 2 | buttons pressed since the last read, same bits, latched, cleared on read |
| 3–4 | X, int16 LE, full scale = full range (head yaw by default) |
| 5–6 | Y, int16 LE (head pitch) |
| 7 | flags: bit 0 X/Y valid, bit 1 fault, bit 2 X/Y are deltas, bit 3 pressure ok |

Full contract: `SipNPuff/docs/I2C_TARGET_PROTOCOL.md`. Badge-side plan for using it:
`bunnyfeedingfrenzy/claude_tufty_handoff.md` §8 (`SipPuffFire`).

**Wiring.** Cap Pico **GP18 → badge SDA, GP19 → badge SCL, GND → GND**. No 3.3 V wire
when the cap has its own supply. Pull-ups on the badge only. The badge's Qw/ST port is
reported as I2C0 on GP4 / GP5 with the RTC on the same bus — unverified until the step-0
scan in the handoff.

## License

See [Licensing](#licensing) at the top.
