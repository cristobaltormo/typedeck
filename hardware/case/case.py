"""Two-part printed case for an Arduino Leonardo with a USB Host Shield on top. Units are millimetres."""

import sys
from pathlib import Path

from build123d import *

PCB_L, PCB_W, PCB_T = 68.58, 53.34, 1.6
HOLES = [(13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)]
HOLE_D = 3.2
MICRO_Y, MICRO_W, MICRO_H, MICRO_OVER = 38.1, 8.6, 2.8, 0.84
JACK_Y, JACK_W, JACK_H, JACK_X0, JACK_X1 = 8.4, 9.0, 11.0, -2.0, 12.0
RESET1 = (6.35, 49.4)
RESET_BODY, RESET_H = 6.0, 4.3
HDR_W, HDR1_H, HDR2_H = 2.54, 8.5, 9.0
HEADERS = [(18.8, 41.66, 50.8), (45.72, 63.5, 50.8), (27.94, 45.72, 2.54), (50.8, 63.5, 2.54)]

SH_X0 = PCB_L - 54.6
SH_T = 1.6
USBA_Y, USBA_W, USBA_H, USBA_X0, USBA_X1 = 21.0, 13.1, 5.7, 13.0, 30.0
RESET2 = (23.7, 3.6)
RESET2_CAP_D, RESET2_ERROR = 3.5, 3.0

WALL = 2.0
FLOOR = 2.0
STANDOFF_H, STANDOFF_R = 4.0, 3.2
PIN_D, PIN_UP = 2.8, 2.4
PCB_Z = FLOOR + STANDOFF_H
SH_Z = PCB_Z + PCB_T + HDR1_H
SH_TOP = SH_Z + SH_T
COMP_TOP = SH_TOP + HDR2_H
TOP_CLEAR = 2.0
BASE_H = COMP_TOP + TOP_CLEAR

IN_X0, IN_X1 = -5.0, 73.0
IN_Y0, IN_Y1 = -4.0, PCB_W + 4.0
OUT_X0, OUT_X1 = IN_X0 - WALL, IN_X1 + WALL
OUT_Y0, OUT_Y1 = IN_Y0 - WALL, IN_Y1 + WALL
OUT_L, OUT_W = OUT_X1 - OUT_X0, OUT_Y1 - OUT_Y0
CX, CY = (OUT_X0 + OUT_X1) / 2, (OUT_Y0 + OUT_Y1) / 2
R_OUT = 4.0

POST_R, POST_INSET = 3.2, 3.4
PILOT_D, PILOT_DEPTH = 2.6, 12.0
LID_HOLE_D = 3.4
POSTS = [(OUT_X0 + POST_INSET, OUT_Y0 + POST_INSET), (OUT_X0 + POST_INSET, OUT_Y1 - POST_INSET),
         (OUT_X1 - POST_INSET, OUT_Y0 + POST_INSET), (OUT_X1 - POST_INSET, OUT_Y1 - POST_INSET)]

LID_T = 2.4
LIP_H, LIP_WALL, LIP_CLEAR = 2.5, 1.2, 0.2
TUBE_OD, TUBE_ID = 7.2, 4.0
TUBE_END_GAP = 2.0
PEG_D, PEG_GAP = 5.0, 0.6
PEGS = [(66.04, 7.62), (66.04, 35.56)]
WINDOW = (RESET2[0], RESET2[1] + 0.2)
WINDOW_L, WINDOW_W, WINDOW_R = 13.0, 10.2, 2.0

MICRO_OPEN = (11.0, 8.0)
USBA_OPEN = (17.0, 11.0)
JACK_OPEN = (13.0, 13.0)
USBA_Z = SH_TOP + USBA_H / 2
MICRO_Z = PCB_Z + PCB_T + MICRO_H / 2
JACK_Z = PCB_Z + PCB_T + JACK_H / 2

VENT_W, VENT_L, VENT_PITCH = 1.6, 16.0, 4.0
VENT_XS = [32.0 + i * VENT_PITCH for i in range(7)]
VENT_Y = 26.7


def vbox(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0,
                                                       align=(Align.CENTER, Align.CENTER, Align.MIN))


def chamfer_bottom(part, size):
    z = part.bounding_box().min.Z
    edges = part.edges().filter_by(lambda e: abs(e.center().Z - z) < 1e-4 and e.bounding_box().size.Z < 1e-4)
    return part.chamfer(size, None, list(edges))


def footprint(x0, x1, y0, y1, z0, z1, r):
    b = vbox(x0, x1, y0, y1, z0, z1)
    return b.fillet(r, b.edges().filter_by(Axis.Z))


shell = footprint(OUT_X0, OUT_X1, OUT_Y0, OUT_Y1, 0, BASE_H, R_OUT)
base = shell - vbox(IN_X0, IN_X1, IN_Y0, IN_Y1, FLOOR, BASE_H + 1)

for px, py in POSTS:
    post = Pos(px, py, 0) * Cylinder(POST_R, BASE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    base += post & shell

for hx, hy in HOLES:
    so = Pos(hx, hy, FLOOR - 0.01) * Cylinder(STANDOFF_R, STANDOFF_H + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    pin = Pos(hx, hy, PCB_Z - 0.01) * Cylinder(PIN_D / 2, PIN_UP + PCB_T - 0.8 + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    pin = pin.chamfer(0.5, None, pin.edges().sort_by(Axis.Z)[-1:])
    base += so + pin

for px, py in POSTS:
    base -= Pos(px, py, BASE_H - PILOT_DEPTH) * Cylinder(PILOT_D / 2, PILOT_DEPTH + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))


def west_opening(y, z, size):
    return vbox(OUT_X0 - 1, IN_X0 + 1, y - size[0] / 2, y + size[0] / 2, z - size[1] / 2, z + size[1] / 2)


base -= west_opening(MICRO_Y, MICRO_Z, MICRO_OPEN)
base -= west_opening(USBA_Y, USBA_Z, USBA_OPEN)
base -= west_opening(JACK_Y, JACK_Z, JACK_OPEN)
base = chamfer_bottom(base, 0.8)

lid = footprint(OUT_X0, OUT_X1, OUT_Y0, OUT_Y1, 0, LID_T, R_OUT)
lip_o = vbox(IN_X0 + LIP_CLEAR, IN_X1 - LIP_CLEAR, IN_Y0 + LIP_CLEAR, IN_Y1 - LIP_CLEAR, LID_T - 0.01, LID_T + LIP_H)
lip_i = vbox(IN_X0 + LIP_CLEAR + LIP_WALL, IN_X1 - LIP_CLEAR - LIP_WALL, IN_Y0 + LIP_CLEAR + LIP_WALL,
             IN_Y1 - LIP_CLEAR - LIP_WALL, LID_T - 0.01, LID_T + LIP_H + 1)
lip = lip_o - lip_i
CORNER = POST_INSET - WALL + POST_R + 0.3
for x0, x1 in ((IN_X0 - 1, IN_X0 + CORNER), (IN_X1 - CORNER, IN_X1 + 1)):
    for y0, y1 in ((IN_Y0 - 1, IN_Y0 + CORNER), (IN_Y1 - CORNER, IN_Y1 + 1)):
        lip -= vbox(x0, x1, y0, y1, 0, 3 * (LID_T + LIP_H))
lid += lip


def mirror_y(pos):
    return pos[0], 2 * CY - pos[1]


tx, ty = mirror_y(RESET1)
tube_len = BASE_H - (PCB_Z + PCB_T + RESET_H + TUBE_END_GAP)
lid += Pos(tx, ty, LID_T - 0.01) * Cylinder(TUBE_OD / 2, tube_len + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
lid -= Pos(tx, ty, -1) * Cylinder(TUBE_ID / 2, LID_T + tube_len + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))

wx, wy = mirror_y(WINDOW)
lid -= footprint(wx - WINDOW_L / 2, wx + WINDOW_L / 2, wy - WINDOW_W / 2, wy + WINDOW_W / 2, -1, LID_T + 1, WINDOW_R)

for px, py in map(mirror_y, PEGS):
    peg_len = BASE_H - (SH_TOP + PEG_GAP)
    lid += Pos(px, py, LID_T - 0.01) * Cylinder(PEG_D / 2, peg_len + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))

for px, py in POSTS:
    lid -= Pos(px, py, -1) * Cylinder(LID_HOLE_D / 2, LID_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))

for vx in VENT_XS:
    slot = Pos(vx, VENT_Y, -1) * Box(VENT_W, VENT_L, LID_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    slot = slot.fillet(VENT_W / 2 - 0.01, slot.edges().filter_by(Axis.Z))
    lid -= slot

lid = chamfer_bottom(lid, 0.6)

hole_cutters = [Pos(hx, hy, 0) * Cylinder(HOLE_D / 2, 100) for hx, hy in HOLES]
leo = vbox(0, PCB_L, 0, PCB_W, PCB_Z, PCB_Z + PCB_T)
for c in hole_cutters:
    leo -= c
leo += vbox(-MICRO_OVER, 5.0, MICRO_Y - MICRO_W / 2, MICRO_Y + MICRO_W / 2, PCB_Z + PCB_T, PCB_Z + PCB_T + MICRO_H)
leo += vbox(JACK_X0, JACK_X1, JACK_Y - JACK_W / 2, JACK_Y + JACK_W / 2, PCB_Z + PCB_T, PCB_Z + PCB_T + JACK_H)
leo += vbox(RESET1[0] - RESET_BODY / 2, RESET1[0] + RESET_BODY / 2, RESET1[1] - RESET_BODY / 2,
            RESET1[1] + RESET_BODY / 2, PCB_Z + PCB_T, PCB_Z + PCB_T + RESET_H)
for x0, x1, y in HEADERS:
    leo += vbox(x0 - HDR_W / 2, x1 + HDR_W / 2, y - HDR_W / 2, y + HDR_W / 2, PCB_Z + PCB_T, SH_Z)

shield = vbox(SH_X0, PCB_L, 0, PCB_W, SH_Z, SH_TOP)
shield += vbox(USBA_X0, USBA_X1, USBA_Y - USBA_W / 2, USBA_Y + USBA_W / 2, SH_TOP, SH_TOP + USBA_H)
shield += vbox(RESET2[0] - RESET_BODY / 2, RESET2[0] + RESET_BODY / 2, RESET2[1] - RESET_BODY / 2,
               RESET2[1] + RESET_BODY / 2, SH_TOP, SH_TOP + RESET_H)
for x0, x1, y in HEADERS:
    shield += vbox(x0 - HDR_W / 2, x1 + HDR_W / 2, y - HDR_W / 2, y + HDR_W / 2, SH_TOP, COMP_TOP)

button_path = Pos(RESET2[0], RESET2[1], SH_TOP) * Cylinder(RESET2_CAP_D / 2 + RESET2_ERROR, BASE_H + LID_T + 5 - SH_TOP,
                                                           align=(Align.CENTER, Align.CENTER, Align.MIN))


def overlap(a, b):
    common = a & b
    return common.volume if common else 0.0


lid_asm = Pos(0, 0, BASE_H + LID_T) * (Rot(180, 0, 0) * lid)
lid_asm = Pos(0, 2 * CY, 0) * lid_asm
for name, m in (("leonardo", leo), ("shield", shield)):
    assert overlap(lid_asm, m) < 1e-3, f"lid interferes with {name}"
    assert overlap(base, m) < 1e-3, f"base interferes with {name}"
assert overlap(lid_asm, base) < 1e-3, "lid interferes with base"
assert overlap(lid_asm, button_path) < 1e-3, "lid blocks the shield reset button"
assert len(base.solids()) == 1 and len(lid.solids()) == 1

EXPORT_SOLIDS = {"base": base, "lid": Pos(0, OUT_W + 10.0, 0) * lid}
MATES = {"leonardo": leo, "shield": shield}


def export(out):
    out.mkdir(parents=True, exist_ok=True)
    mesher = Mesher()
    for name, shape in EXPORT_SOLIDS.items():
        single = Pos(0, -shape.bounding_box().min.Y, 0) * shape
        export_step(single, str(out / f"{name}.step"))
        export_stl(single, str(out / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
        shape.label = name
        mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1, part_number=name)
    mesher.write(str(out / "case.3mf"))


if __name__ == "__main__":
    export(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
