# Printables listing draft: Tufty 2350 cap-brim HUD mount

Contest: Pimoroni Badgeware Cyberdecks (https://www.printables.com/contest/536-pimoroni-badgeware-cyberdecks). I could not open the contest page from here, so check its rules (required tag, photo count, licence) before you publish.

## Title
Tufty 2350 Cap Boom HUD: Hands-Free Badge Display at Reading Distance

## Summary (one line)
Wear your Tufty 2350 on an adjustable cap boom, 35 cm in front of your eyes, with a tilt sensor holder and a strap-on button pad for hands-free and accessible play.

## Description

I build open-source assistive tech under TSSFAA (T-Rex Successful, Slightly Famous, Autistic Adult). My Sip-N-Puff lets people play games with their breath; this boom takes the Tufty 2350 off the lanyard and holds it in front of your eyes on a baseball cap, so your hands stay free.

**Why a boom:** my first version held the screen about 10 cm from the eye, too close for most people to focus. People read a phone at about 37 cm (36.8 ± 6.6 cm across 233 people aged 16 to 90, Boccardo 2020), so the boom is set up for 35 cm, a little below straight ahead, and adjusts from about 27 to 44 cm. Over about 50, wear your usual reading glasses.

**What's in it**

- **Brim base:** two plates clamp the brim with 2 zip ties, or with 4 M3 screws into self-tapping bosses.
- **Pitch screw:** an M3 friction screw sets how far the boom points down.
- **No nuts or inserts:** every screw threads into the same self-tapping M3 hole I use in the Chordasaurus case, designed by Thomas. The screw cuts its own thread.
- **Stick:** 10 × 10 mm, printed in two pieces with a coupler, or use 10 mm square aluminium tube.
- **Sliding yoke:** slides along the stick to set the reading distance; one lock screw.
- **Tilt hinge:** an M3 friction screw sets the screen angle (0-75°).
- **Badge cradle:** fitted to the Tufty case model. The badge slides up in from the bottom, two 1.75 mm filament pins lock it, and two M3 screws hold its top corners. Screen, front buttons and back stay open, and a window in the side rail lets you plug in USB-C without taking the badge out.
- **Counterweight box (optional):** zip-ties to the back strap; fill with nuts or fishing weights.
- **Sensor sled and sensor bay (optional):** hold the Multi-Sensor Stick for tilt aiming.
- **Button pad holder (optional):** straps the Qw/ST Pad to a wrist, arm rest or leg. Plug it into the Multi-Sensor Stick's spare Qw/ST port and its buttons stand in for sip and puff.

Bunny Feeding Frenzy runs on the badge; UP+DOWN recentres the aim.

**Print-friendly by design:** every part prints without supports, flat face on the bed, 45° chamfers throughout. Each STL is already in print orientation. A test coupon checks the badge fit before you commit to the full cradle.

## Print settings

- PLA or PETG, 0.4 mm nozzle, 0.2 mm layers
- 3 perimeters (4 on the root and yoke), 15-20 % infill (20 % or more on the sticks)
- No supports. Elephant-foot compensation on if your slicer has it. A brim on the coupler, which stands 50 mm tall.

## Parts to print

| File | Notes |
|---|---|
| coupon_cradle_corner.stl | Print first: checks badge fit |
| boom_base.stl, boom_backing.stl | brim plates, zip-tie version |
| boom_base_screw.stl, boom_backing_screw.stl | brim plates, screw-on version |
| boom_root.stl | 4 perimeters |
| boom_stick_220.stl, boom_stick_150.stl | print a second 220 instead of the 150 for 32-44 cm |
| boom_coupler.stl | use a brim |
| boom_yoke.stl | 4 perimeters |
| cradle.stl | |
| counterweight_box.stl, counterweight_lid.stl | optional |
| stick_sled.stl | optional, tilt sensor |
| pad_holder.stl | optional, button pad |
| stick_bay.stl, stick_bay_cover.stl | optional, closed IMU bay for the stick; screws onto the badge with the badge's two screws |
| boom_assembly_screws.step | the same with the screw-on base |
| boom_assembly.step | whole assembly for CAD at 35 cm, with the eye point and sight line; badge as a plain envelope |

## Hardware

- Pimoroni Tufty 2350 badge
- 4 zip ties (up to 4.8 mm wide), or for the screw-on base 4 × M3 × 12 screws and 4 washers (M3 × 14 for a brim thicker than 4.5 mm)
- 1 × M3 × 20 and 1 × M3 × 30 socket-head screws (pitch and tilt)
- 4 × M3 × 10 socket-head screws (lock screws)
- 2 × M3 × 12 socket-head screws (badge to cradle), or 2 × M3 × 14 with the stick bay on the badge
- No nuts or inserts: every hole is a self-tapping M3 hole
- 2 × 15 mm of 1.75 mm filament (lock pins)
- Optional: 100-150 g of steel nuts or fishing weights; Pimoroni Multi-Sensor Stick, Qw/ST Pad, 2 × M2.5 × 6 mm screws, 20 mm hook-and-loop strap, Qw/ST cables

## Assembly

1. Put the base on top of the brim, front edges together, and the backing plate under it. Push an awl through the brim at the 4 slots and zip-tie the plates together, one tie per side. Screw-on version: drill the brim through the top plate's 4 holes (3.5 mm) and drive the screws into the backing plate's bosses.
2. Push the long stick through the root and screw the root into the base's fork (M3 × 20 from the left; it threads into the right ear).
3. Join the short stick with the coupler and slide the yoke on.
4. Screw the cradle to the yoke (M3 × 30 from the left; it threads into the right prong), slide the badge in, push in the filament pins, and screw the badge's two top corner holes to the cradle (M3 × 12). With the stick bay: lay the closed bay on the badge's top strip and use M3 × 14 through its ears and the badge.
5. Put the cap on. Slide the yoke until the screen is sharp, lower the boom until the screen sits just below straight ahead, tilt the screen to face you, and tighten everything.
6. Optional: zip-tie the counterweight box to the back strap; tape the sensor sled on, strap the pad holder on, and connect badge → Multi-Sensor Stick → Qw/ST Pad.

## Make it fit you

Everything is parametric (CadQuery). `boom.py` holds the eye position, the designed distance and the clearances; `fit_boom.py` checks clearances and reach. STEP files are included for Fusion 360 and other CAD.

## Credits

Self-tapping M3 hole design: Thomas.

## Tags (suggested)
badgeware, tufty, tufty2350, pimoroni, cyberdeck, hud, head-up display, wearable, assistive technology, accessibility, cap mount, adjustable, no supports

## Files to upload
STLs above, the STEP files, the `cad/*.py` scripts, README.md, plus your photos and the two videos.
