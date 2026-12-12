> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# Cap boom HUD mount for the Tufty 2350

![Worn: the boom runs from the brim to the badge, the screen hangs in front of the eyes](../../docs/photos/side_view_wearing.jpg)

A boom on the cap brim holds the Tufty 2350 about 35 cm in front of your eyes, a little below straight ahead, where most people can read it comfortably. Screws set the boom's pitch, the reading distance and the screen tilt. Every screw threads into the same self-tapping M3 hole as the Chordasaurus case, so there are no inserts; only the pitch and tilt screws also take a nut. Zip ties or 4 M3 screws hold the base on the brim; an optional counterweight box rides on the back strap.

```
brim base (zip-tied or screwed) --M3 pitch screw-- root ==10 mm square stick== yoke --M3 hinge-- cradle (holds the badge)
```

## Why 35 cm

The first version held the screen about 10 cm from the eye, closer than most adults can focus on.

- People hold a phone about 37 cm from their eyes to read it: 36.8 ± 6.6 cm across 233 people aged 16 to 90; 35 cm under 40, 39 cm over 40 ([Boccardo 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8093538)).
- Focusing range shrinks with age. A 40-year-old with weak focusing reaches about 5 dioptres, a near point of 20 cm, and reads comfortably at about twice that ([Hofstetter's formula](https://en.wikipedia.org/wiki/Accommodative_amplitude)).
- So the default is 35 cm, adjustable from about 27 to 44 cm, which covers roughly 90 % of the phone distances above. People over about 50 need their usual reading glasses or progressives at any of these distances.
- At 35 cm the 2.8 inch screen is about 9° wide, and an 8-pixel font is about 14 arc-minutes tall, big enough to read.

The eye position is an assumption: 85 mm behind the brim's front edge and 35 mm below its top face. Set `eye` at the top of `cad/boom.py` to your own and re-run.

## Parts to print (all PASS the no-support check, STLs already in print orientation)

| File | Print | Notes |
|---|---|---|
| `stl/boom_base.stl` | flat face down | Sits on top of the brim. Fork for the pitch screw (counterbore on the left ear, self-tap hole in the right ear); 4 zip-tie slots. |
| `stl/boom_backing.stl` | flat face down | Goes under the brim; the zip ties clamp the brim between the two plates. |
| `stl/boom_base_screw.stl` + `stl/boom_backing_screw.stl` | both flat face down (backing: brim side down, bosses up) | Screw-on option instead of zip ties: 4 × M3 through the brim into the backing's 4 blind self-tap bosses (7.3 mm deep, closed underneath so no tip shows). |
| `stl/boom_root.stl` | standing, as exported | Rides in the fork on the pitch screw. The stick passes through it. 4 perimeters. |
| `stl/boom_stick_220.stl` | lying flat | Rear stick, 10 × 10 mm. Fits a 250 mm bed, or diagonally on 180 × 180. |
| `stl/boom_stick_150.stl` | lying flat | Front extension. Print a second 220 instead for 32 to 44 cm. |
| `stl/boom_coupler.stl` | standing, use a brim | Joins the two sticks, 2 lock screws. |
| `stl/boom_yoke.stl` | standing, as exported | Slides along the stick (lock screw) and carries the cradle hinge. 4 perimeters. |
| `stl/cradle.stl` | back face down | The badge slides up in from the bottom; 2 filament pins below it lock it in, and 2 M3 screws through the badge's top corner holes hold it to the frame. An 18 × 13 mm window in the left rail (right, seen from the back) leaves the USB-C port free for a cable with the badge in place. |
| `stl/counterweight_box.stl` + `stl/counterweight_lid.stl` | floor down, lid plate down | Optional. 50 × 30 × 16 mm inside; press-fit lid; 2 zip-tie tunnels under the floor. |
| `stl/coupon_cradle_corner.stl` | first | Top-right corner of the cradle, to check the badge slide before the full cradle. |

PLA or PETG, 0.2 mm layers, 3 perimeters (4 on the root and yoke), 20 % infill on the sticks or more. No supports. Turn on elephant-foot compensation if your slicer has it.

A 10 mm square aluminium tube cut to length can replace both printed sticks and the coupler. It is about 12 times stiffer, so the screen shakes less when you move your head.

## Hardware

- Zip ties up to 4.8 mm wide: 2 for the base, 2 for the counterweight.
Every screw hole is the Chordasaurus case's self-tapping M3 cavity (`cad/M3ThreadCutter.step`, used through `cad/selftap.py`): a 3.2 mm bore with three ribs at 2.6 mm that the screw cuts its thread into, and a 1.5 mm lead-in. Use ordinary M3 socket-head (ISO 4762) machine screws; the first insertion cuts the thread. Where the hole lies sideways in print, the two upper ribs get a small fill underneath so they print without supports.

The self-tapping hole comes from Thomas Sanladerer's work: [Made with Layers](https://www.youtube.com/@MadeWithLayers).

- Screw-on base instead: 4 × M3 × 12 screws + 4 washers for a brim 1.5 to 4.5 mm thick, or M3 × 14 for 3.5 to 6.5 mm.
- 1 × M3 × 30 + 1 M3 nut: pitch (head in the left ear's counterbore, through the right ear, nut on the end).
- 1 × M3 × 35 (or × 40) + 1 M3 nut: screen tilt (head in the left prong's counterbore, through the right prong, nut on the end).
- Changed after the first assembly: that build used an M3 × 20 and an M3 × 30 threaded into the right ear and prong, with no nut.
- 4 × M3 × 10: lock screws (root 1, coupler 2, yoke 1).
- 2 × M3 × 12: badge to cradle, through the badge's top corner holes into the cradle's top blocks (self-tap holes that go right through). With the stick bay on the badge, 2 × M3 × 14 instead: they go through the bay's ears as well.
- No inserts. The only nuts are the two on the pitch and tilt screws.
- 2 × 15 mm pieces of 1.75 mm filament: badge lock pins.
- Counterweight: steel nuts or fishing weights (about 100 g of steel or 150 g of lead fills the box).

## Assembly

1. Put the base on the brim's top with its front edge on the brim's front edge, and the backing plate underneath. Push an awl through the brim at the 4 slots. Run one zip tie down the front slot and up the back slot on each side, and pull them tight.
   Screw-on option: hold the top plate on the brim with its front edge on the brim's front edge and drill the brim at its 4 holes with a 3.5 mm bit. Put the backing plate underneath and drive the 4 screws, with washers, from the top into its bosses; the first turn in cuts the thread. Don't overtighten: the brim should be clamped, not crushed.
2. Push the 220 stick through the root. Put the root in the fork and drive the M3 × 30 in from the left through both ears, and screw an M3 nut onto the end, tight enough to hold the angle.
3. Join the 150 stick with the coupler and its 2 lock screws. Slide the yoke on from the front.
4. Put the cradle knuckle between the yoke's hinge prongs and drive the M3 × 35 in from the left through both prongs, and screw an M3 nut onto the end, snug enough to hold the tilt. Then slide the badge in, push in the filament pins, and screw the badge's two top corner holes to the cradle with the 2 × M3 × 12. With the stick bay: put the Multi-Sensor Stick in the bay, press the cover on, lay the bay on the badge's top strip with its ears over the corner holes, and drive the 2 × M3 × 14 through ear and badge into the cradle.
5. Put the cap on. Slide the yoke until the screen is sharp and comfortable, then tighten its lock screw. Loosen the pitch screw's nut and lower the boom until the screen sits just below your straight-ahead view, then tighten it. Tilt the screen to face your eyes. Trim any stick that sticks out past the yoke.
6. Optional: fill the counterweight box, press on the lid and zip-tie it to the back strap.

The hinge tilts 0-75° relative to the boom. At the default set-up the boom points about 14° down and the screen is tilted about 2° on the hinge.

## Weight

The badge is out on a long lever, so the cap wants to tip forward.

- Front load: the badge (Pimoroni doesn't list its weight; weigh yours), about 20 to 25 g of cradle, 10 g of yoke and the front stick.
- At 35 cm the badge sits about 30 cm ahead of the pitch screw. Fully balancing it on the back strap would take roughly 4 to 5 times the front weight, too heavy to wear. The box holds 100 to 150 g, which takes some of the load off; a snug cap or a fitted cap does the rest.
- The pitch screw's friction holds the boom easily when tightened; the sticks bend about 3 to 4 mm under the badge in PLA, much less in aluminium.

## Measure before the full print

- `eye` and `target_d` at the top of `cad/boom.py` (eye position and the designed distance). `brim_t` in `cad/cap_hud_mount.py` sets the backing plate position in the assembly only.
- The cradle (`cad/cradle_v2.py`) is cut from Pimoroni's Tufty case model with 0.2 mm slip all round. If the slide is tight, raise `slip` and re-run. The badge's corner holes are 3.0 mm in Pimoroni's model, so an M3 screw is a snug fit through them. The script needs Pimoroni's Tufty case STEP saved next to it as `badge_case_solid_w_holes.step`; it isn't included here.
- `joint_clear` 0.15 mm total sets the stick sockets (10.15 mm) and the fork gap.

## Close mount (first version)

`brim_clip`, `arm` and `coupon_brim_slice` in `stl/` and `step/` are the first, magnetic close mount. Its tilt hinge now takes an M3 × 30 into a self-tap hole in the arm's right prong instead of an M3 × 40 and nylock. It holds the screen about 10 cm from the eye, too close for most people to focus, so it is no longer the main mount and is left out of the upload. The boom has no magnetic pop-off: at this lever length the magnets would let the screen nod and pop off with head movement.

## Optional accessories (`cad/accessories.py`, `cad/stick_bay.py`)

| File | Print | Notes |
|---|---|---|
| `stl/stick_sled.stl` | base down | Holds the Multi-Sensor Stick for tilt. Stick it on with VHB tape (cap top, cradle top, anywhere) or sew / zip-tie it through the 4 corner holes. The stick slides in from either end and both Qw/ST ends stay free. |
| `stl/stick_bay.stl` + `stl/stick_bay_cover.stl` | bay floor down, cover top down | Closed IMU bay for the Multi-Sensor Stick (`cad/stick_bay.py`). Press-fit cover clamps the board's long edges; a Qw/ST cable window at each end. An ear at each end with a 3.4 mm hole, 72 mm apart: the same spacing as the badge's top corner holes, so the bay sits on the badge's top strip and the badge's two screws (M3 × 14 with the bay) go through ear and badge into the cradle. Elsewhere: VHB under the floor or 2 × M3 through the ears. `step/stick_bay_cutter.step` cuts a matching pocket into any other part. |
| `stl/pad_holder.stl` | base down | Holds the Qw/ST Pad with 2 × M2.5 × 6 mm screws (self-tapping into 2.2 mm standoff holes; the pad's holes are M2.5, so the M3 Chordasaurus cavity doesn't fit here). Slots take a 20 mm strap for a wrist, arm rest or thigh. Top edge and floor are open so the Qw/ST cable can go any way; plug it into the stick's spare Qw/ST port. |

Measure: `stick_board_t` and `pad_board_t` (PCB thickness, set to 1.6 mm). Pad size and hole spacing came from Pimoroni's listing (58 × 25 mm, M2.5 holes 52 mm apart, 3 mm in from the top corners).

## Recenter

The mount changes nothing in the software. Use your existing recentre (UP+DOWN together in Bunny Feeding Frenzy, double sip on the cap). The badge's own UP and DOWN buttons stay uncovered: the right rail's front lip starts 1 mm outside them.

## Assembly files

- `docs/boom_assembly.png`: side view at the default 35 cm with the eye point and sight line, the boom exploded, and how to adjust it.
- `step/boom_assembly.step`: every boom part and the hardware at the default set-up, plus the counterweight on the back strap, a brim reference, an eye-point sphere and the line of sight. The badge is a plain envelope. `cad/boom_assembly.py` rebuilds it; `cad/fit_boom.py` re-runs the clearance and reach checks.
- `step/boom_assembly_screws.step`, `docs/boom_screw_attachment.png`: the same with the screw-on base, its screws and washers. `python3 boom_assembly.py --screws` rebuilds them.
- `step/boom_assembly_with_tufty_model.step`: the same with Pimoroni's case model, for checking in Fusion. It stays out of the public upload.
- `docs/assembly_guide_zip_ties.pdf`, `docs/assembly_guide_screws.pdf`: step-by-step assembly with an exploded picture per step, for one 220 mm stick (screen about 22 cm from the eye). `cad/assembly_guide.py` rebuilds them.
- `step/assembly.step`, `docs/assembly_exploded.png`: the first close mount, kept for reference.
