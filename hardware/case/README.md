# Printed case

A two-part case for the Arduino Leonardo with the USB Host Shield stacked on it. It prints without supports and closes with four
screws. [Español](README.es.md)

<p align="center">
  <img src="../../docs/images/case.png" alt="The case open, with the two boards drawn as simple blocks, and closed" width="100%">
</p>

## Files

| File | Use it for |
|---|---|
| [`case.3mf`](case.3mf) | printing: both parts on one plate, in millimetres and already in print orientation |
| [`base.stl`](base.stl), [`lid.stl`](lid.stl) | printing, one file per part; what most printing services ask for |
| [`base.step`](base.step), [`lid.step`](lid.step) | editing in Fusion, FreeCAD, SolidWorks, Onshape and similar |
| [`case.py`](case.py) | the source: every measurement is a named value at the top |

## What you need

| Part | Quantity | Notes |
|---|---|---|
| Printed base | 1 | 82 × 65.3 × 28.7 mm, about 34 g |
| Printed lid | 1 | 82 × 65.3 × 17.2 mm, about 17 g |
| M3 × 10 mm self-tapping screws for plastic, pan head | 4 | they cut their own thread in the 2.6 mm holes of the base; 8 to 12 mm also works, 16 mm is too long |

No nuts, no inserts, and no screws for the boards: the Leonardo sits on four pins.

## Does it fit my boards

It was made for a Keystudio Leonardo R3 (KS0248) and a Yanmis USB Host Shield 2.0. The Leonardo follows the official Arduino
drawing, so other full-size Leonardo boards with a micro-USB socket should fit. Shields vary more between makers. Check yours:

- the shield is the short kind, about 55 mm long, with the USB socket at the same end as the Leonardo's micro-USB;
- the keyboard's USB plug, with its plastic body, fits through a 17 × 11 mm opening, and the micro-USB plug through an 11 × 8 mm one.
  The sockets are set back from the wall, so wide adapters and dongles do not reach;
- nothing on the shield is more than 11 mm above its board, except the reset button, which has a window above it.

**What has been tested:** the shield was not measured with a caliper; its dimensions come from photos, checked by the first print.
The base is the one in daily use on the reference setup. The lid changed after that print: it had a narrow guide tube over the
shield's reset button that did not line up and hit the button. It is now an open window that leaves 3 mm of margin on every side.
This version of the lid has passed the checks on the model but has not been printed yet.

## Print settings

| Setting | Value |
|---|---|
| Material | PETG |
| Nozzle and layer | 0.4 mm, 0.2 mm |
| Walls | 5 in the base, 4 in the lid |
| Infill | 20 %, 5 top and 5 bottom layers |
| Supports, brim | none |
| Orientation | as exported: base with the open side up, lid with its outer face on the bed |

The top edge of the keyboard's USB opening is a 17 mm bridge: print bridges slowly (20 to 30 mm/s) with the fan at full speed. The
10 mm edge above the power jack opening is held at one end only, so it may droop a little. It does not affect the fit; if your
printer struggles there, paint a small support under that edge.

## Assembly

1. Unplug everything and stack the shield on the Leonardo.
2. Lower the boards into the base, USB sockets towards the openings, until the Leonardo rests on the four pins. Do not force it: if a
   pin is tight, sand it a little.
3. Put the lid on with its window above the shield's reset button and the small round hole above the Leonardo's.
4. Tighten the four screws until the lid closes, and no further: the thread is plastic. If you open it again, turn the screw backwards
   until it drops into its old thread before tightening.

Both buttons restart the board. Press the one in the window with the tip of a pen, or the Leonardo's through the round hole with a
straightened paper clip.

## No printer

You can order it from [Capalia 3D](https://capalia3d.com/en?ref=CRISTOBAL-835): upload `base.stl` and `lid.stl`, choose PETG and
you see the price before paying. It ships to mainland Spain and is paid with Bizum. The four screws are not part of the files, so
get them separately or ask the shop.

It is a friend's shop and that is a referral link, so I may get something if you buy through it. The files are the same ones
everybody gets, and any other printing service can use them.

## Changing it

Edit the values at the top of `case.py` and run it with Python 3.11 to 3.14 and [build123d](https://github.com/gumyr/build123d)
0.13. It stops if a part touches a board or the other part, or covers the reset button, and otherwise rewrites the STEP, STL and
3MF files:

```sh
python3 -m venv .venv-case
.venv-case/bin/pip install build123d==0.13.0
.venv-case/bin/python hardware/case/case.py
```

`RESET2` is the position of the shield's reset button and the window follows it, `USBA_Y` the centre of its USB socket and `TOP_CLEAR` the air above the stack.
Positions are measured from the corner of the Leonardo next to the power jack. If you print it with another shield, tell us in an issue
whether it fits.

## License

MIT, like the rest of the project.
