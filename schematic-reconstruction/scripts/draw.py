"""Single-sheet review drawing helpers. Geometry in 1.27 mm grid steps."""

import copy, uuid, shutil, re, json
from pathlib import Path
import sexpdata as s


def get(t, k):
    return [a for a in t if isinstance(a, list) and str(a[0]) == k]


def one(t, k):
    return get(t, k)[0]


def u():
    return str(uuid.uuid4())


def q(x):
    return round(x * 1.27, 4)


def xy(x, y):
    return f"{q(x)} {q(y)}"


class Drawing:
    def __init__(self, source):
        self.source = Path(source)
        self.sch = s.loads(self.source.read_text(encoding="utf8"))
        if get(self.sch, "sheet"):
            raise ValueError("Hierarchical design requires a separate adapter")
        self.items = []
        self.libs = []
        self.pins = {}
        self.lines = []
        self.orig = {}
        for part in get(self.sch, "symbol"):
            props = {a[1]: a[2] for a in get(part, "property")}
            ref = props["Reference"]
            if (
                not re.fullmatch(r"[A-Za-z]+[0-9]+", ref)
                or ref in self.orig
                or get(part, "mirror")
                or one(part, "unit")[1] != 1
            ):
                raise ValueError(
                    "Unsupported reference, multi-unit or mirrored symbol " + ref
                )
            if [a[1] for a in get(part, "property")][:2] != ["Reference", "Value"]:
                raise ValueError("Unexpected property order")
            self.orig[ref] = part

    def emit(self, t):
        self.items.append(s.loads(t[:-1] + ' (uuid "' + u() + '"))'))

    def wire(self, *ps):
        for a, b in zip(ps, ps[1:]):
            if a != b:
                self.emit(
                    f"(wire(pts(xy {xy(*a)})(xy {xy(*b)}))(stroke(width 0)(type default)))"
                )

    def dot(self, x, y):
        self.emit(f"(junction(at {xy(x,y)})(diameter 0)(color 0 0 0 0))")

    def tag(self, x, y, t):
        self.emit(
            f"(label {json.dumps(t,ensure_ascii=False)}(at {xy(x,y)} 0)(effects(font(size 1.2 1.2))(justify left bottom)))"
        )

    def text(self, x, y, t, z=1.4, b=False):
        self.emit(
            f'(text {json.dumps(t,ensure_ascii=False)}(exclude_from_sim no)(at {xy(x,y)} 0)(effects(font(size {z} {z}){"(bold yes)" if b else ""})(justify left)))'
        )

    def line(self, *p):
        self.lines.append(p)

    def box(self, x, y, X, Y):
        self.line((x, y), (X, y), (X, Y), (x, Y), (x, y))

    def pin(self, n, x, y):
        if str(n) in self.pins:
            raise ValueError("Repeated pin")
        self.pins[str(n)] = (x, y)

    def finish(self, r, x, y, tx, ty, vx, vy):
        t = copy.deepcopy(self.orig.pop(r))
        name = "View_" + r
        lib = "Review:" + name
        one(t, "lib_id")[1] = lib
        one(t, "at")[1:] = [q(x), q(y), 0]
        for a, (i, j) in zip(get(t, "property"), [(tx, ty), (vx, vy), (x, y), (x, y)]):
            one(a, "at")[1:] = [q(i), q(j), 0]
        if set(self.pins) != {p[1] for p in get(t, "pin")}:
            raise ValueError("Pin set differs for " + r)
        z = f'(symbol "{lib}"(pin_numbers(hide yes))(pin_names(hide yes))(exclude_from_sim no)(in_bom yes)(on_board yes)(property "Reference" "{r.rstrip("0123456789")}"(at 0 0 0)(effects(font(size 1.27 1.27))))(property "Value" "{name}"(at 0 0 0)(effects(font(size 1.27 1.27))))(symbol "{name}_0_1"'
        for path in self.lines:
            z += (
                "(polyline(pts"
                + "".join("(xy " + xy(a - x, y - b) + ")" for a, b in path)
                + ")(stroke(width 0.28)(type default))(fill(type none)))"
            )
        z += f')(symbol "{name}_1_1"'
        for n, (a, b) in self.pins.items():
            z += f'(pin passive line(at {xy(a-x,y-b)} 0)(length 0)(name "~"(effects(font(size 1 1))))(number "{n}"(effects(font(size 1 1)))))'
        self.libs.append(s.loads(z + "))"))
        self.items.append(t)
        self.pins.clear()
        self.lines.clear()

    def rc(self, r, x, y, v=False, flip=False):
        def p(a, b):
            return (x + b, y + a) if v else (x + a, y + b)

        for k in [-1, 1]:
            self.pin(1 if (k == -1) ^ flip else 2, *p(k * 4, 0))
            self.line(p(k * 4, 0), p(k * (2 if r[0] == "R" else 0.55), 0))
            if r[0] == "C":
                self.line(p(k * 0.55, -2), p(k * 0.55, 2))
        if r[0] == "R":
            self.line(
                *[
                    p(a, b)
                    for a, b in [
                        (-2, -0.88),
                        (2, -0.88),
                        (2, 0.88),
                        (-2, 0.88),
                        (-2, -0.88),
                    ]
                ]
            )
        self.finish(
            r,
            x,
            y,
            x + 6 if v else x,
            y - 1.2 if v else y - 4.6,
            x + 6 if v else x,
            y + 1.2 if v else y - 2.5,
        )

    def ground(self, x, y):
        self.wire((x, y), (x, y + 2))
        self.tag(x, y + 2, "GND")
        for h, w in [(0, 1.6), (0.6, 1), (1.2, 0.45)]:
            self.emit(
                f"(polyline(pts(xy {xy(x-w,y+2+h)})(xy {xy(x+w,y+2+h)}))(stroke(width 0.25)(type default))(fill(type none)))"
            )

    def save(self, folder):
        if self.orig or self.lines or self.pins:
            raise ValueError(f"Incomplete drawing {list(self.orig)}")
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=False)
        sch = self.sch
        root = (
            [sch[0]]
            + [
                a
                for a in sch[1:]
                if str(a[0]) in ("version", "generator", "uuid", "paper", "title_block")
            ]
            + [[s.Symbol("lib_symbols")] + self.libs]
            + self.items
            + get(sch, "sheet_instances")
        )
        (folder / self.source.name).write_text(s.dumps(root), encoding="utf8")
        (folder / "Review.kicad_sym").write_text(
            '(kicad_symbol_lib(version 20250114)(generator "eeschema")'
            + "".join(s.dumps(a).replace("Review:", "") for a in self.libs)
            + ")",
            encoding="utf8",
        )
        (folder / "sym-lib-table").write_text(
            '(sym_lib_table (version 7) (lib (name "Review")(type "KiCad")(uri "${KIPRJMOD}/Review.kicad_sym")(options "")(descr "")))'
        )
        pro = self.source.with_suffix(".kicad_pro")
        if pro.exists():
            shutil.copy2(pro, folder / pro.name)
