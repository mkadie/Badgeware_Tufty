#!/usr/bin/env python3
"""Make the cap versions of the stock Badgeware apps from a badge drive backup.

    python3 tools/make_cap_apps.py ../backups/tufty-20261203-163016

For every app in CAP_APPS it writes apps/<app>/__init__.py = the stock file with
the capkit block on top, and apps/<app>/cap.json = that app's mapping quirks.
It also patches the launcher (apps/menu/__init__.py, app.py): the cap drives
the menu, a plus marks every app that has a cap.json, and a plus beside the
battery shows that the cap is connected.  The stock files are left alone;
tools/deploy_cap_apps.sh copies only these files over the badge's own.
Re-run it after a firmware update brings new stock apps.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "apps")

# app -> cap.json (see lib/capkit.py DEFAULTS for the keys)
CAP_APPS = {
    "30_minutes_to_alpha_centauri": {"note": "fly with the head (both axes), sip/puff = boost, any = skip story",
                                     "diagonals": True},
    "badge": {"note": "head = scroll / switch, sip = B"},
    "bee_amazed": {"note": "steer the bee with the head, sip = B"},
    "clock": {"note": "head L/R = clock style, up = dark mode, down = colours, sip = time sync",
              "repeat": False},
    "demos": {"note": "head up/down = next / previous demo"},
    "extend_a_squirrel": {"note": "steer with the head, sip = start", "repeat": False},
    "gallery": {"note": "head L/R = previous / next picture, sip = B"},
    "hydrate": {"note": "sip = menu, head L/R = -/+ (held 0.8 s = big steps), down = add, up held = reset",
                "repeat": False, "held_after_ms": 800},
    "iss_tracker": {"note": "head up/down = held UP/DOWN, sip = B"},
    "plucky_cluck": {"note": "sip or puff = flap"},
    "sense": {"note": "head L/R = pick a sensor, sip = full view"},
    "sketchy_sketch": {"note": "draw with the head (both axes)", "diagonals": True},
    "snarky_sciuridae": {"note": "head L/R = A/C, sip = B", "repeat": False},
    "tennis": {"note": "head up/down = paddle, sip = serve"},
    "tomato": {"note": "sip = start / pause"},
}
NOT_CAP = {"mass_storage": "reboots straight into USB disk mode: nothing to control",
           "menu": "the launcher: patched separately (cap navigation + plus marks)"}


def block(app):
    return (
        "# Sip-N-Puff cap or Qw/ST Pad + stick: head = arrow buttons, sip/puff/+/- = B, long puff or +- = HOME.\n"
        "# Added by Badgeware_Tufty/badge_apps/tools/make_cap_apps.py; see /system/lib/capkit.py.\n"
        "import sys as _capsys\n"
        "if \"/system/lib\" not in _capsys.path:\n"
        "    _capsys.path.append(\"/system/lib\")\n"
        "try:\n"
        "    import capkit\n"
        "    badge = capkit.install(\"/system/apps/%s\")\n"
        "except Exception as _caperr:   # no capkit: the plain buttons, as stock\n"
        "    print(\"[capkit] not loaded:\", _caperr)\n\n" % app
    )


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def sub(text, old, new, what):
    if text.count(old) != 1:
        sys.exit("menu patch failed (%s): stock launcher changed?" % what)
    return text.replace(old, new)


def patch_menu(src):
    init = open(os.path.join(src, "menu", "__init__.py")).read()
    init = sub(init, "import ui\n",
               "import ui\n\n"
               "# Sip-N-Puff cap or Qw/ST Pad drives the menu too (no HOME gesture here: this is home;\n"
               "# pad + launches, pad - only recentres when held)\n"
               "try:\n"
               "    import capkit\n"
               "    badge = capkit.install(\"/system/apps/menu\", home=False, minus=None)\n"
               "except Exception as _caperr:   # no capkit: the plain buttons, as stock\n"
               "    print(\"[capkit] not loaded:\", _caperr)\n", "import")
    init = sub(init, "sys.path.insert(0, \"/\")\n",
               "sys.path.insert(0, \"/\")\n"
               "if \"/system/lib\" not in sys.path:\n"
               "    sys.path.append(\"/system/lib\")\n", "path")
    init = sub(init, "    ui.draw_header()\n",
               "    ui.draw_header()\n\n"
               "    # a plus left of the battery while the Sip-N-Puff cap or a Qw/ST Pad is connected\n"
               "    if getattr(badge, \"alive\", False):\n"
               "        screen.pen = ui.phosphor\n"
               "        screen.rectangle(127, 7, 6, 2)\n"
               "        screen.rectangle(129, 5, 2, 6)\n", "header")
    app = open(os.path.join(src, "menu", "app.py")).read()
    app = sub(app, "        self.spin = False\n        collection.append(self)\n",
              "        self.spin = False\n"
              "        # cap.json = the app runs from the Sip-N-Puff cap: a plus on its icon\n"
              "        self.cap = file_exists(f\"{path}/cap.json\")\n"
              "        collection.append(self)\n", "init")
    app = sub(app, "                    24\n                )\n            )\n",
              "                    24\n                )\n            )\n\n"
              "        # the cap plus, top right corner of the tile\n"
              "        if self.cap and not self.spin:\n"
              "            cx = int(self.pos.x) + 14\n"
              "            cy = int(self.pos.y) - 14\n"
              "            screen.pen = color.rgb(0, 0, 0, 170)\n"
              "            screen.shape(shape.rounded_rectangle(cx - 5, cy - 5, 10, 10, 5))\n"
              "            screen.pen = color.rgb(120, 255, 140, 255 if self.active else 150)\n"
              "            screen.rectangle(cx - 3, cy - 1, 6, 2)\n"
              "            screen.rectangle(cx - 1, cy - 3, 2, 6)\n", "draw")
    write(os.path.join(OUT, "menu", "__init__.py"), init)
    write(os.path.join(OUT, "menu", "app.py"), app)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = os.path.join(sys.argv[1], "apps")
    stock = sorted(d for d in os.listdir(src) if os.path.isdir(os.path.join(src, d)))
    unknown = [d for d in stock if d not in CAP_APPS and d not in NOT_CAP and d != "bunny_feeding_frenzy"]
    if unknown:
        print("new stock apps, not reviewed yet (left stock):", ", ".join(unknown))
    for app, cfg in CAP_APPS.items():
        text = open(os.path.join(src, app, "__init__.py")).read()
        write(os.path.join(OUT, app, "__init__.py"), block(app) + text)
        write(os.path.join(OUT, app, "cap.json"), json.dumps(cfg, indent=1) + "\n")
    patch_menu(src)
    print("wrote %d cap apps + the launcher patch to %s" % (len(CAP_APPS), os.path.normpath(OUT)))


if __name__ == "__main__":
    main()
