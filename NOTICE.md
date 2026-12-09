# Notice

Required Notice: Copyright (c) 2026 Michael Kadie (https://github.com/mkadie/Badgeware_Tufty)

## What is under which licence

**[PolyForm Noncommercial License 1.0.0](LICENSE.md)** covers everything in this repository
that isn't listed below: the cap layer (`badge_apps/lib/`), Cap Setup
(`badge_apps/apps/cap_setup/`), the tools and tests, the cap mount (CAD scripts, STL, STEP,
PDFs, pictures), the guides, photos and screenshots. You may use, change and share it for
any noncommercial purpose. For commercial use, ask.

**Third-party parts keep their own licences:**

- `badge_apps/apps/*` except `cap_setup`: Pimoroni's stock Tufty 2350 apps from
  <https://github.com/pimoroni/tufty2350>, each with a capkit block added at the top. MIT
  License, Copyright (c) 2026 Pimoroni Ltd; the full text is in
  [`badge_apps/LICENSE-PIMORONI-MIT.txt`](badge_apps/LICENSE-PIMORONI-MIT.txt). The
  added blocks are under the same MIT terms, so these files stay MIT as a whole.
- `badge_apps/lib/qwstpad_badge.py` takes the Qw/ST Pad's button bit map from Pimoroni's
  qwstpad-micropython.
- The submodules are separate projects with their own licences:
  [`SipNPuff`](https://github.com/mkadie/SipNPuff) (MIT) and
  [`bunnyfeedingfrenzy`](https://github.com/mkadie/bunnyfeedingfrenzy) (PolyForm
  Noncommercial 1.0.0).
- Pimoroni's Tufty case model (`badge_case_solid_w_holes.step`), which the cradle is
  fitted to, and the thread-cutter body `M3ThreadCutter.step` are not included.
