> **Unreviewed ADHD slop / Brain Dump post AI assistant pass**

# How to play Bunny Feeding Frenzy on the badge

*An input-device trainer from [R.O.A.R.](https://tssfaa.com): aim a carrot, feed the
bunnies before they escape.* It runs on the Tufty 2350 with the badge's own buttons,
with the **Sip-N-Puff cap** ([guide](sipnpuff_cap.md)), or with the **Qw/ST Pad and
Multi-Sensor Stick** ([guide](pad_and_stick.md)).

| | |
|---|---|
| ![Title screen](screenshots/bff_title.png) | ![Playing at level 3, with blue, purple and white bunnies and a carrot in the air](screenshots/bff_play.png) |
| **Title**: the yellow frame is the button the pad has picked | **Playing**: score, level timer and the carrots you have left are along the top; the clouds sit in the corners |

## The goal

Bunnies hop out of the bushes and head for the far side of the field. **Throw carrots
to feed them before they get away.**

1. **Aim** at a bunny. The red crosshair shows where the carrot will land.
2. **Throw.** Carrots are lobbed and take a hop or two to land, so **aim ahead of a
   hopping bunny**. Bunnies sometimes stop, rear up and change direction.
3. **Fed!** The bunny munches and floats up happy. Faster bunnies are worth more
   points, and a wasted carrot costs 5.
4. A bunny that reaches the far side **escapes**, and you lose one of your carrots
   (lives) in the top-right corner. After a loss the field clears for a short breather.
   Lose all **3** and the game is over.

Each level brings faster bunnies, more points per feed, and more bunnies on the field at
once. You clear a level by feeding enough bunnies or by outlasting the timer bar at the
top, whichever comes first.

## Advanced bunnies (on by default on the badge)

From **level 2**, some bunnies come in colours:

| Bunny | Feeding it… |
|---|---|
| **Blue** | charges the **Rain** cloud (top right) |
| **Purple** | charges the **Sleep** cloud (top left) |
| **Rainbow** | gives you an extra carrot (life), up to 6 |
| **Gold** | turns on **double points** for 10 s, and it stacks. A gold bunny appears when a coloured bunny's cloud is already charged |

To use a charged cloud, **aim at it and throw**:

* **Rain**: a 3 s carrot shower that feeds every bunny on the field, including ones
  that pop out during it.
* **Sleep**: freezes every bunny for 5 s.

You can turn advanced bunnies off under **Settings → ADVANCED BUNNIES**.

## Controls

| | Badge buttons | Sip-N-Puff cap | Qw/ST Pad + stick |
|---|---|---|---|
| Aim | A / C / UP / DOWN; hold to speed up | turn and tilt your head (HEAD) | tilt your head (TILT); the d-pad aims when there's no stick |
| Throw | B | sip or puff | + or − |
| Pause | A + C together | double puff | L + R together |
| Recentre the aim | UP + DOWN together | UP + DOWN on the badge | hold − for 1.5 s (or U + D) |
| Menu buttons | aim at a button, press B | point at a button, sip | d-pad moves the yellow frame, + presses it, a short − goes back |
| Leave the game | HOME, or QUIT on the title | QUIT on the title | − on the title, or QUIT |

When the pad is plugged in, the on-screen words name its buttons: "B OR + TO START",
"B or + resumes, - quits".

| | |
|---|---|
| ![Paused](screenshots/bff_pause.png) | ![Quit to menu? YES is picked](screenshots/bff_quit.png) |
| **Pause** (L + R on the pad): + resumes, − asks whether to quit | **Quit to menu?** + on YES goes to the title; − cancels |

## Settings

| | |
|---|---|
| ![Settings screen](screenshots/bff_settings.png) | ![Help, page 1 of 7](screenshots/bff_help.png) |
| **Settings**: here the frame is on FLIP L/R | **Help**: + turns the page |

* **DIFFICULTY 1–5**: higher means faster bunnies and faster levels. The badge starts on 1 (Easy).
* **CONTROL (aim)**: **KEYS** (the arrows), **TILT** (the Multi-Sensor Stick) or
  **HEAD** (the cap). Plugging in the cap switches to HEAD, and plugging in the pad
  switches to TILT. The game remembers a different choice for each.
* **ADVANCED BUNNIES**: on or off.
* **FIRE**: **B/PUFF** (a press throws), **HOLD** (hold the aim still for 0.6 s and
  it throws) or **AUTO** (it throws by itself every quarter second; you only aim).
  HOLD and AUTO are there for players who can aim but find it hard to press.
* **AIM FLIP**: **FLIP L/R** and **FLIP U/D** reverse the tilt or head aim. TILT and
  HEAD each keep their own flips, and the row shows the ones for the aim in use.

## High scores

Beat a top score and you enter up to 5 letters for the table, which is kept between
games:

* **Badge buttons:** UP/DOWN change the letter, C adds the next one, A removes one, B saves.
* **Cap:** sip = next letter, puff = next slot, double sip = remove, double puff = save.
* **Pad:** the d-pad's up/down/right/left work like UP/DOWN/C/A, and + saves.

![Game over, with the high score table](screenshots/bff_gameover.png)

---

*These screenshots come from the badge simulator in the game repository
(`tools/doc_shots.py`). They use the game's real artwork, but the lettering is a
stand-in font, so it looks a little different on the badge.*
