"""HUSH A0 only. Requires the original project, supplied separately."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from draw import Drawing, xy

d = Drawing(sys.argv[1])
d.text(13, 15, "HUSH     /     A0      -      Stereo audio carrier", 3.4, True)
d.text(
    13,
    21,
    "REVIEW COPY     /     Both channels shown in run position.    SW1 grounds the output jacks in mute.",
    1.55,
)
d.text(13, 30, "01    Electret input", 2, True)
d.text(62, 30, "02    Non-inverting preamp", 2, True)
d.text(136, 30, "03    Daisy Seed", 2, True)
d.text(211, 30, "04    Attenuator and mute", 2, True)
for j in range(2):
    y = 50 + 54 * j
    o = y + 4

    def R(n):
        return "R" + str(n + j)

    def C(n):
        return "C" + str(n + j)

    d.text(25, y - 9, ["LEFT", "RIGHT"][j], 1.45, True)
    d.wire((23, y), (32, y), (40, y))
    d.dot(32, y)
    d.rc(R(1), 32, y - 7, True)
    d.wire((32, y - 11), (32, y - 13))
    d.tag(32, y - 13, "VA")
    d.wire((32, y - 3), (32, y))
    d.rc(C(1), 44, y, False, True)
    d.wire((48, y), (53, y), (68, y))
    d.dot(53, y)
    d.rc(R(3), 53, y - 7, True, not j)
    d.wire((53, y - 11), (53, y - 13))
    d.tag(53, y - 13, "MID")
    d.wire((53, y - 3), (53, y))
    d.wire((68, y + 8), (63, y + 8), (63, y + 18))
    d.dot(63, y + 18)
    d.rc(R(5), 81, y + 18, False, True)
    d.wire((63, y + 18), (77, y + 18))
    d.wire((85, y + 18), (92, y + 18), (92, o))
    d.dot(92, o)
    d.rc(R(7), 63, y + 25, True)
    d.wire((63, y + 18), (63, y + 21))
    d.rc(C(3), 63, y + 36, True)
    d.wire((63, y + 29), (63, y + 32))
    d.ground(63, y + 40)
    d.wire((88, o), (92, o), (98, o))
    d.rc(C(5), 102, o)
    d.wire((106, o), (113, o), (133, o))
    d.dot(113, o)
    d.rc(R(9), 113, o + 9, True)
    d.wire((113, o), (113, o + 5))
    d.ground(113, o + 13)
    d.wire((195, o), (211, o))
    d.rc(R(14), 215, o)
    d.wire((219, o), (229, o), (251, o))
    d.dot(229, o)
    d.rc(R(16), 229, o + 9, True)
    d.wire((229, o), (229, o + 5))
    d.ground(229, o + 13)
    d.wire((251, o + 10), (251, o + 12))
    d.ground(251, o + 12)
    d.wire((267, o + 5), (279, o + 5), (295, o + 5))
    d.dot(279, o + 5)
    d.rc(R(18), 279, o + 14, True)
    d.wire((279, o + 5), (279, o + 10))
    d.ground(279, o + 18)
for j in range(2):
    y = 50 + 54 * j
    d.line((71, y - 5), (71, y + 13), (86, y + 4), (71, y - 5))
    d.line((86, y + 4), (88, y + 4))
    for i, n in enumerate([[3, 2, 1], [5, 6, 7]][j]):
        a, b = [(68, y), (68, y + 8), (88, y + 4)][i]
        d.pin(n, a, b)
        if i < 2:
            d.line((a, b), (a + 3, b))
        d.text(a - 1, b - 1.5, str(n), 1.1)
    d.text(72, y, "+", 1.6)
    d.text(72, y + 8, "−", 1.6)
    d.text(76, y + 4, "AB"[j], 1.4, True)
d.pin(8, 76, 41)
d.line((76, 41), (76, 48))
d.tag(76, 41, "VA")
d.text(74, 43, "8", 1.1)
d.pin(4, 73, 63)
d.line((73, 61.8), (73, 63))
d.ground(73, 63)
d.text(70, 64, "4", 1.1)
d.finish("U2", 78, 81, 89, 39, 89, 42)
for r, x, y, dx in [("J1", 23, 50, -1), ("J2", 295, 59, 1)]:
    d.box(x + dx * 2, y - 4, x + dx * 10, y + 64)
    for n, b in [("T", y), ("R", y + 54), ("S", y + 60)]:
        d.pin(n, x, b)
        d.line((x, b), (x + dx * 2, b))
        d.text(x + dx * 6 - 1, b, n)
    d.wire((x, y + 60), (x - dx * 4, y + 60))
    d.ground(x - dx * 4, y + 60)
    d.finish(r, x, y, x + dx * 6, y + 70, x + dx * 6, y + 73)
for j in range(2):
    y = 54 + 54 * j
    for i, n in enumerate([[1, 3, 2], [6, 4, 5]][j]):
        a, b = [(251, y), (251, y + 10), (267, y + 5)][i]
        d.pin(n, a, b)
        d.line((a, b), (a + (3 if i < 2 else -3), b))
        d.text(a - 1, b - 2, str(n), 1.2)
        h = a + (3 if i < 2 else -3)
        d.box(h - 0.5, b - 0.5, h + 0.5, b + 0.5)
    d.line((254, y), (264, y + 5))
    d.text(249, y - 5, "RUN", 1.2)
    d.text(249, y + 18, "MUTE", 1.2)
for y in range(59, 110, 4):
    d.line((259, y), (259, y + 2))
d.finish("SW1", 259, 82, 259, 39, 259, 42)
d.box(136, 40, 192, 137)
for n, x, y, k in [
    (16, 133, 54, "IN L"),
    (17, 133, 108, "IN R"),
    (18, 195, 54, "OUT L"),
    (19, 195, 108, "OUT R"),
]:
    d.pin(n, x, y)
    d.line((x, y), (136 if x == 133 else 192, y))
    d.text(138 if x == 133 else 180, y, str(n) + "  " + k)
for i, n in enumerate(list(range(1, 16)) + list(range(22, 31)) + [39]):
    x = 133 if i < 13 else 195
    y = 62 + 3 * (i % 13)
    d.pin(n, x, y)
    d.line((x, y), (136 if x == 133 else 192, y))
    d.text(138 if x == 133 else 188, y, str(n), 1.12)
    d.emit(f"(no_connect(at {xy(x,y)}))")
for i, n in enumerate([21, 20, 40]):
    x = 150 + 14 * i
    d.pin(n, x, 37)
    d.line((x, 37), (x, 40))
    d.text(x - 3, 43, ["21  A3V3", "20  AGND", "40  DGND"][i], 1.15)
    d.tag(x, 37, "A3V3" if i == 0 else "GND")
for i in range(8):
    x = 143 + 6 * i
    d.pin(31 + i, x, 140)
    d.line((x, 137), (x, 140))
    d.text(x - 1, 134, str(31 + i), 1.15)
d.finish("U1", 164, 87, 164, 73, 164, 77)
d.text(150, 86, "×   Unused module pins", 1.25)
d.box(139, 166, 195, 176)
for i, n in enumerate([8, 7, 6, 5, 4, 3, 2, 9, 1]):
    x = 143 + 6 * i
    d.pin(n, x, 163)
    d.line((x, 163), (x, 166))
    d.text(x - 1, 169, str(n), 1.12)
    if i < 8:
        d.wire((x, 140), (x, 163))
    else:
        d.tag(x, 163, "GND")
    d.text(
        x - 2,
        173,
        ["MCLK", "SD B", "SD A", "FS", "SCK", "TX", "RX", "3V3", "GND"][i],
        1.02,
    )
d.finish("J3", 167, 171, 167, 180, 167, 183)
d.text(139, 191, "Optional digital expansion header", 1.4, True)
d.text(13, 153, "05    Analog supply and midpoint", 2, True)
d.tag(14, 166, "A3V3")
d.wire((14, 166), (23, 166))
d.rc("R11", 27, 166)
d.wire((31, 166), (41, 166), (57, 166), (73, 166), (91, 166))
d.tag(73, 166, "VA")
for i, x in enumerate([41, 57, 73]):
    d.dot(x, 166)
    d.rc("C" + str(7 + i), x, 179, True)
    d.wire((x, 166), (x, 175))
    d.wire((x, 183), (x, 196))
    d.dot(x, 196) if i else None
d.rc("R12", 91, 173, True)
d.rc("R13", 91, 189, True)
d.rc("C10", 109, 189, True)
d.wire((91, 166), (91, 169))
d.wire((91, 177), (91, 181), (91, 185))
d.dot(91, 181)
d.tag(91, 181, "MID")
d.wire((91, 181), (109, 181), (109, 185))
d.wire((109, 193), (109, 196), (91, 196), (73, 196), (57, 196), (41, 196))
d.wire((91, 193), (91, 196))
d.dot(91, 196)
d.ground(91, 196)
d.text(214, 153, "06    Mounting holes", 2, True)
for j in range(4):
    x = 222 + 20 * j
    d.box(x - 2, 164, x + 2, 168)
    d.finish("H" + str(j + 1), x, 166, x, 161, x, 171)
d.text(214, 181, "H1–H4     /     No electrical connections", 1.4)
d.text(
    13,
    211,
    "HUSH A0   /   Review drawing only     -     Local wiring replaces signal labels.    U2 supply pins serve both amplifiers.",
    1.42,
    True,
)

d.save(sys.argv[2])
