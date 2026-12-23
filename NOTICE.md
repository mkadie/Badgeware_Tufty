# What is under which licence

The hardware and the badge software made for this repository are open source, under the MIT licence.
Copyright (c) 2026 Michael Kadie (<https://github.com/mkadie/Badgeware_Tufty>)

| Part | Folders and file types | Licence |
|---|---|---|
| Hardware | `cap_mount/`: CAD scripts, STL, STEP, build guides and pictures | [MIT](LICENSE-HARDWARE.txt) |
| Badge software and everything else | `badge_apps/lib/`, `badge_apps/apps/cap_setup/`, tools, tests, guides, photos and screenshots | [MIT](LICENSE) |

The MIT text says "Software". For the hardware, read that as the design files: you may use, copy, change and sell them,
and make and sell parts from them. Keep the copyright notice.

**Third-party parts keep their own licences:**

- `badge_apps/apps/*` except `cap_setup`: Pimoroni's stock Tufty 2350 apps from
  <https://github.com/pimoroni/tufty2350>, each with a capkit block added at the top. MIT
  License, Copyright (c) 2026 Pimoroni Ltd; the full text is in
  [`badge_apps/LICENSE-PIMORONI-MIT.txt`](badge_apps/LICENSE-PIMORONI-MIT.txt).
- `badge_apps/lib/qwstpad_badge.py` takes the Qw/ST Pad's button bit map from Pimoroni's
  qwstpad-micropython.
- The self-tapping screw hole follows Thomas Sanladerer's design (Made with Layers).
- Pimoroni's Tufty case model (`badge_case_solid_w_holes.step`), which the cradle is
  fitted to, and the thread-cutter body `M3ThreadCutter.step` are not included.

**The submodules are separate projects with their own licences:**

- [`SipNPuff`](https://github.com/mkadie/SipNPuff): MIT.
- [`bunnyfeedingfrenzy`](https://github.com/mkadie/bunnyfeedingfrenzy): the game is PolyForm Noncommercial 1.0.0, so it
  is **not** open source.
- [`Standards-For-Assistive-Devices`](https://github.com/mkadie/Standards-For-Assistive-Devices): see that repository.
