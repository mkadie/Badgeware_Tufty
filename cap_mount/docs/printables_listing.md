> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# Printables write-up: Tufty 2350 Cap HUD

Contest: [Pimoroni Badgeware Cyberdecks](https://www.printables.com/contest/536-pimoroni-badgeware-cyberdecks),
entries close **2026-12-09 23:59 UTC**. The contest asks for STL or 3MF files, photos (or
renders, ideally both) and a description. Judging covers quality, printability,
originality, popularity, assembly instructions, photo quality and your other models.

The title and summary go in their own fields. The description is everything between the
two `---` lines below. Paste it from `printables_description.html` (built by
`tools/listing_html.py`: open it in a browser, select all, copy), so the headings, lists
and links keep their formatting. The files to upload are in `print_sets/printables_upload/`.


## Title

Tufty 2350 Cap HUD: a hands-free game console for an open-source Sip-N-Puff

## Summary

A cap-brim boom that holds a Pimoroni Tufty 2350 at reading distance in front of your
eyes, so you can play it by breath and head movement with my open-source Sip-N-Puff, or by
head tilt and a strap-on button pad. Prints without supports.

## Description (paste from printables_description.html)

---

**Video: coming soon.**

I build open-source assistive technology under **TSSFAA** (T-Rex Successful, Slightly
Famous, Autistic Adult): <https://tssfaa.com>. My **Sip-N-Puff** is a low-cost breath
switch with head tracking that lets people play games and use a computer without their
hands. For this contest I turned the Tufty 2350 into its **front end**: a screen and game
console worn on a baseball cap, driven entirely by sip, puff and head movement.

The badge hangs on an adjustable boom about 35 cm in front of your eyes, a little below
straight ahead, where most people can read a phone comfortably. Your hands stay free, and
the screen moves with your head.

### Three ways to play

- **Sip-N-Puff cap:** the Sip-N-Puff's Pico talks to the badge over its Qw/ST (I2C)
  port; only three wires are needed. Turn or tilt your head to steer, sip or puff to press.
  The badge's own apps run this way too (15 of the 16 it ships with), plus the game.
- **Button pad + head tilt:** no breath switch needed. A Pimoroni Multi-Sensor Stick in a
  printed bay on top of the badge turns head tilt into arrow presses, and a Qw/ST Pad
  strapped to a wrist, arm rest or leg gives you 10 buttons. This is the set-up in the
  photos.
- **The badge's own buttons:** everything still works normally with nothing plugged in.

A **Cap Setup** app on the badge sets the tilt threshold, flips, auto-repeat and the
long-puff exit, and shows your head pose live, so a carer can tune it for the person
using it.

### Bunny Feeding Frenzy

The game in the photos is *Bunny Feeding Frenzy*, an input-device trainer from R.O.A.R.
(<https://tssfaa.com>), ported to the badge. Bunnies hop out of the bushes; aim with your
head and throw carrots by sip, puff or button to feed them before they escape. From
level 2 coloured bunnies charge a Rain cloud (feeds every bunny on the field) and a Sleep
cloud (freezes them), rainbow bunnies give an extra life, and gold bunnies double your
points. For players who can aim but find pressing hard, it can throw for you when you
hold the aim still, or every quarter second. High scores are saved on the badge.

### Software (open source)

- **Everything for the badge**, with the guides, the CAD and these files:
  <https://github.com/mkadie/Badgeware_Tufty>
  - How to play Bunny Feeding Frenzy:
    <https://github.com/mkadie/Badgeware_Tufty/blob/main/docs/bunny_feeding_frenzy.md>
  - Sip-N-Puff cap set-up and wiring:
    <https://github.com/mkadie/Badgeware_Tufty/blob/main/docs/sipnpuff_cap.md>
  - Button pad + head tilt set-up:
    <https://github.com/mkadie/Badgeware_Tufty/blob/main/docs/pad_and_stick.md>
- **The game:** <https://github.com/mkadie/bunnyfeedingfrenzy> (branch `badgeware-port`)
- **The Sip-N-Puff firmware:** <https://github.com/mkadie/SipNPuff> (branch
  `i2c-target-badge` for the badge link). One text file on the device's USB drive
  switches it between USB mouse, keyboard, Xbox Adaptive Controller and badge modes, no
  reflashing.

Installing takes two scripts: double-tap RESET on the badge so it shows up as a drive,
run `badge_apps/tools/deploy_cap_apps.sh` and `bunnyfeedingfrenzy/tools/deploy.sh`, then
press RESET. The guides above walk through it.

### Why a boom

My first version held the screen about 10 cm from the eye, too close for most people to
focus. People read a phone at about 37 cm (36.8 ± 6.6 cm across 233 people aged 16 to
90, Boccardo 2020), so the boom is designed for 35 cm and adjusts from about 27 to 44 cm.
Over about 50, wear your usual reading glasses.

### What's in it

- **Brim plates:** clamp the brim with 2 zip ties, or with 4 M3 screws.
- **Root and pitch screw:** an M3 screw and nut set how far the boom points down.
- **Stick:** 10 × 10 mm, one 220 mm piece, or 220 + 150 with a coupler for the full
  35 cm. A 10 mm square aluminium tube works too.
- **Sliding yoke:** slides along the stick to set the reading distance; one lock screw.
- **Tilt hinge and cradle:** an M3 screw and nut set the screen angle (0-75°). The badge
  slides up into the cradle, two pieces of 1.75 mm filament lock it, and its two top
  corner screws hold it. The screen, buttons and back stay open, and a window in the side
  rail leaves the USB-C port free.
- **Stick bay (optional):** a closed bay for the Multi-Sensor Stick that sits on top of
  the badge, held by the badge's own two screws.
- **Pad holder (optional):** holds the Qw/ST Pad on a 20 mm strap.
- **Counterweight box (optional):** zip-ties to the cap's back strap.

**Print-friendly by design:** every part prints without supports, flat face on the bed,
with 45° chamfers throughout, and every STL is already in print orientation. No inserts:
every screw hole is a self-tapping M3 hole, so the screw cuts its own thread. A small test
coupon checks the badge fit before you print the cradle.

### Print settings

- PLA or PETG, 0.4 mm nozzle, 0.2 mm layers
- 3 perimeters (4 on the root and yoke), 15-20 % infill (20 % or more on the sticks)
- No supports. Turn on elephant-foot compensation if your slicer has it. Use a brim on
  the coupler, which stands 50 mm tall.

### Parts to print

- `coupon_cradle_corner.stl`: print first, checks the badge fit
- `boom_base.stl` + `boom_backing.stl`: brim plates, zip-tie version
- or `boom_base_screw.stl` + `boom_backing_screw.stl`: brim plates, screw-on version
- `boom_root.stl`, `boom_yoke.stl`: 4 perimeters
- `boom_stick_220.stl`, plus `boom_stick_150.stl` and `boom_coupler.stl` for the full
  35 cm reach
- `cradle.stl`
- Optional: `stick_bay.stl` + `stick_bay_cover.stl`, `pad_holder.stl`, `stick_sled.stl`,
  `counterweight_box.stl` + `counterweight_lid.stl`

### Hardware

- Pimoroni Tufty 2350
- 2 zip ties up to 4.8 mm wide, or for the screw-on base 4 × M3 × 12 screws and 4 washers
  (M3 × 14 for a brim over 4.5 mm)
- 1 × M3 × 30 and 1 × M3 × 35 (or × 40) socket-head screws, with 2 M3 nuts (pitch and tilt)
- 2 × M3 × 10 lock screws (4 with the coupler)
- 2 × M3 × 12 (badge to cradle), or 2 × M3 × 14 with the stick bay
- 2 × 15 mm of 1.75 mm filament (badge lock pins)
- Optional: Pimoroni Multi-Sensor Stick, Qw/ST Pad, Qw/ST cables, 2 × M2.5 × 6 mm screws
  and a 20 mm strap for the pad holder, 100-150 g of nuts for the counterweight
- For the Sip-N-Puff: <https://github.com/mkadie/SipNPuff>

### Assembly

Step-by-step PDFs with an exploded picture for every step are included (zip-tie and
screw-on versions). In short:

1. Clamp the brim between the two plates with zip ties (or screws).
2. Push the stick through the root, set the root in the base's fork, and fit the M3 × 30
   pitch screw with its nut.
3. Slide the yoke onto the front of the stick and snug its lock screw.
4. Hang the cradle from the yoke on the M3 × 35 and its nut, slide the badge in, push in
   the two filament pins, and screw the badge's top corners to the cradle (through the
   stick bay if you use one).
5. Put the cap on. Slide the yoke until the screen is sharp, lower the boom until the
   screen sits just below straight ahead, tilt the screen to face you, and tighten
   everything.

### Make it fit you

Everything is parametric CadQuery: set your eye position and preferred distance at the
top of `cad/boom.py` and re-run. STEP files are included for Fusion 360 and other CAD.

### Credits

- The self-tapping screw hole follows Thomas Sanladerer's work at Made with Layers:
  <https://www.youtube.com/@MadeWithLayers>
- The cradle is fitted to Pimoroni's Tufty 2350 case model.
- Reading distance: Boccardo 2020, <https://pmc.ncbi.nlm.nih.gov/articles/PMC8093538>

### Licence

The models and the badge software are free for noncommercial use (PolyForm Noncommercial
1.0.0 in the repositories). The Sip-N-Puff firmware is MIT.

More of my projects and the Sip-N-Puff: <https://tssfaa.com>

---

## Files to upload (`print_sets/printables_upload/`)

- `1_stl/`: the 17 models, already in print orientation (the contest requires STL or 3MF)
- `2_step/` and `3_assembly_pdfs/`: under "Other files"
- `4_images/`: the gallery, numbered in the order below

The two `*_with_tufty_model.step` assemblies stay out: they contain Pimoroni's own badge
model.

## Photos (upload in this order)

1. `front_view_wearing.jpg`: wearing it, pad in hand (cover photo)
2. `wearer_view_game_over.jpg`: what the wearer sees
3. `side_view_wearing.jpg`: side view, the boom and the screen angle
4. `cap_mount_held_out.jpg`: the whole mount on the cap, pad hanging below
5. `bff_play.png`, `bff_title.png`: the game (screenshots from the simulator)
6. `cap_setup_pad.png`: Cap Setup with the pad and stick
7. `boom_assembly.png`, `stick_bay_exploded.png`, `parts_on_bed.png`: renders

## Tags

badgeware, tufty, tufty2350, pimoroni, cyberdeck, hud, wearable, assistive technology,
accessibility, sip and puff, adaptive gaming, hands-free, no supports

## Category and licence

Category: Gadgets (or Hobby & Makers). Licence on Printables: **Creative Commons,
Attribution, Noncommercial** (CC BY-NC) is the closest match to the repositories'
PolyForm Noncommercial 1.0.0. The Sip-N-Puff firmware is MIT.
