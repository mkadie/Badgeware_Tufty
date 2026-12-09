# cap_mount: hand-off for Claude Code

Cap-brim HUD mount for the Pimoroni Tufty 2350, for the Printables "Badgeware Cyberdecks" contest
(entries close 2026-12-09 23:59 UTC). Start with `docs/README.md` (parts, hardware, assembly);
this file is where things stand and what is left.

## State (2026-12-08)

- **Main mount: the cap boom** (`cad/boom.py`). Brim base (zip-tied, or 4 × M3 screw-on) → pitch
  fork → root → 10 × 10 mm stick (220 + 150 with a coupler, or 10 mm square aluminium tube) →
  sliding yoke → tilt hinge → cradle v2 → badge. Optional counterweight box on the back strap.
- **First version: the magnetic close mount** (`cad/cap_hud_mount.py`: brim_clip, arm, cradle v1).
  T-Rex printed it: the screen sat about 10 cm from the eye, too close to focus. Kept for reference,
  not in the Printables upload.
- **Cradle v2** (`cad/cradle_v2.py`) is cut from Pimoroni's Tufty case model with 0.2 mm slip;
  the badge slides up from below and two 1.75 mm filament pins lock it.
- **Dec 8 frame changes (T-Rex's notes after the first print, nothing else changed):** two self-tap
  M3 holes through the top blocks at the badge's top corner holes (x = ±36, z = 39 in the badge frame;
  lead-in on the face behind the tab, through to the back, 0.4 mm mouth chamfer on the bed face);
  2 × M3 × 12 screw the badge to the frame. An oversized USB-C window through the left rail
  (the badge's -X edge: left looking at the screen, right seen from the back), 18 mm along the edge
  × 13 mm, centred on the port (z = 0, y 2-15), with a 9 mm bridge and 45° shoulders on the print-up
  side. T-Rex wrote "right side looking head on", but the port is on -X in Pimoroni's model and in
  their back-view photo, so the window is on that side. Parameters: `tab_hole_*`, `usb_*` at the top
  of `cradle_v2.py`. Schedule is tight: change only what T-Rex asks.
- **Stick bay on the badge (Dec 8, T-Rex's ask):** the bay's two side ears (x = ±15) are replaced by an
  ear at each end with a 3.4 mm hole at x = ±36, the badge's corner-hole spacing (`ear_x`, `badge_hole_z`
  in `stick_bay.py`; `fit_boom.py` asserts they match `cradle_v2.tab_hole_*`). Slide the badge in, close the
  bay, lay it on the badge's top strip (floor on the tab, centred on z = 39) and drive 2 × M3 × 14 through
  ear + badge into the cradle: about 10 mm in the self-tap hole, tip 2 mm short of the cradle's back. The
  ears are 2.4 mm, flat on the bed, below the cable windows. Side ears had to go: on the badge the lower
  one would hit the case below the tab. In CAD the bay, cover and screws don't touch the badge or cradle
  and clear the yoke and sticks from tilt -7° to 75° (the cradle itself touches the yoke below 0°).
  `boom_assembly` now shows the bay on the badge.
- **Accessories:** Multi-Sensor Stick sled and Qw/ST Pad holder (`cad/accessories.py`), closed
  stick bay with press-fit cover (`cad/stick_bay.py`).
- **Every screw hole is the Chordasaurus self-tapping M3 cavity** (`cad/selftap.py`; credit: Thomas
  Sanladerer, Made with Layers, https://www.youtube.com/@MadeWithLayers), so there are
  no inserts. Lock screws: 4 × M3 × 10. Badge to cradle: 2 × M3 × 12 (× 14 with the stick bay on it). Pitch: M3 × 30 + nut. Tilt: M3 × 35 (or × 40) + nut (changed from M3 × 20 / × 30 with no nut after the first assembly). Screw-on
  brim: 4 × M3 × 12 (brim 1.5-4.5 mm) or × 14 (3.5-6.5 mm). Pad holder stays M2.5 into 2.2 mm holes
  (the pad's holes are M2.5). The cradle knuckle and the stick bay ears are plain clearance holes.
- `printables_listing.md` (paste-ready text) and `videos.md` (two 60 s shot lists) are in `docs/`.

## Design assumptions (change at the top of the scripts and re-run)

- Head frame: X right, Y forward, Z up; brim top Z = 0, brim front edge Y = 0.
- `eye` in `boom.py`: (0, -85, -35) mm, 85 behind the brim edge and 35 below its top. Assumed, not
  measured on T-Rex.
- `target_d` 350 mm, `gaze_down` 12° below straight ahead. Basis: Boccardo 2020, n = 233, phone
  reading distance 36.8 ± 6.6 cm. Reach: 220 + 150 stick about 27-37 cm; 220 + 220 about 32-44 cm.
- `brim_t` 4.0 mm in `cap_hud_mount.py` (only places the backing plate in the assembly).
- `joint_clear` 0.15 mm total (T-Rex's printers): stick sockets 10.15 mm, knuckle slot.
- House print rules: no supports, 45° overhangs, flat bed face, STLs exported in print orientation.

## Self-tap hole spec

From chord_braille `mech/case` (v7b, CHANGELOG): `M3ThreadCutter.step`, T-Rex's cutter body. A
3.2 mm bore with three ribs at 2.6 mm that the screw cuts, a 1.5 mm lead-in at the entry face,
7.3 mm deep blind cavities (7.0 mm of thread). Counterbores for the hinge screw heads are 6.4 × 2.5.
Where a hole lies sideways in print, `selftap.py` turns a lobe up, adds a 45° teardrop roof and fills
under the two upper ribs at 42° so the hole prints without supports.

## Files kept out of git (copy them in to rebuild)

- `cad/M3ThreadCutter.step`: T-Rex's cutter, from the private chord_braille repo
  (`mech/case/M3ThreadCutter.step`). Copy it into `cad/`, or set `SELF_TAP_STEP=/path/to/it`.
  Every part with a screw hole needs it to rebuild. The committed STL/STEP already have the holes.
- `cad/badge_case_solid_w_holes.step`: Pimoroni's Tufty case model. `cradle_v2.py`, `boom.py`'s fit
  checks and the assemblies need it. Not ours to publish.
- `step/*_with_tufty_model.step`: assemblies containing that model.

`cad/.gitignore` lists all three.

## Rebuild

```bash
pip install cadquery matplotlib shapely numpy
cd cap_mount/cad
python3 cradle_v2.py            # cradle + corner coupon (needs the badge STEP)
python3 boom.py                 # boom parts, counterweight, screw-on plates -> ../stl ../step
python3 fit_boom.py             # pitch / tilt clearance and reach per stick combination
python3 boom_assembly.py        # step/boom_assembly.step + docs/boom_assembly.png
python3 boom_assembly.py --screws   # screw-on assembly + docs/boom_screw_attachment.png
python3 accessories.py; python3 stick_bay.py; python3 assembly.py   # accessories, close mount
python3 stick_bay_figure.py      # docs/stick_bay_exploded.png (bay, and bay on the badge)
python3 assembly_guide.py        # docs/assembly_guide_{zip_ties,screws}.pdf: step-by-step exploded views, single 220 stick (about 4 min)
```

Don't run `cap_hud_mount.py` by itself: it re-exports cradle v1 over `stl/cradle.stl`. To rebuild
only the close-mount arm, import it and export `make_arm()`.

Check every STL with the fdm-print-design skill's checker
(`check_printability.py stl/*.stl`). Last run: all 20 PASS.

## Verified vs not

Verified in CAD: every part passes the no-support check. Assembled overlaps are 0 (screws threading
the self-tap ribs aside). The root and stick clear the base for pitch -15° to 50°. The cradle clears
the yoke for tilt 0-75° (it touches at -10°). The badge model has no overlap with cradle v2.

Not verified:
- **Print and fit:** nothing of the boom has been printed yet. Check first: the stick in the
  root, yoke and coupler sockets; the self-tap holes in sideways-printed parts (root, yoke, coupler,
  pitch fork). T-Rex has printed cradle v2 and the badge sits in it (Dec 8 photos); the Dec 8
  screw holes and USB-C window are not printed yet. The badge's corner holes are 3.0 mm in
  Pimoroni's model, so the M3 screws are snug through them; check a USB-C plug fits the window.
- **Badge weight and balance:** Pimoroni doesn't list the badge's weight. Full balance would need
  about 4-5 × the front weight on the back strap. The counterweight box holds 100-150 g, so it only
  takes part of the load.
- **Brim thickness** (4.0 mm assumed) and the eye position: measure on the real cap and wearer.
- **Stick stiffness:** about 3-4 mm of droop in PLA, estimated rather than measured.

## Open items (T-Rex)

1. Print, fit and photograph the boom and accessories.
2. Shoot the 2 short videos (`docs/videos.md`).
3. Publish on Printables by Tuesday 2026-12-08 (`docs/printables_listing.md`); entries close
   2026-12-09 23:59 UTC.
