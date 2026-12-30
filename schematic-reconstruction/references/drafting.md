# Drafting guide

## How to make a page readable

- Start at the external connector. Lay out the main path left to right, rails above and returns below. Keep distinct grounds distinct. Align repeated channels so differences stand out.
- Show the topology. Draw the op amp as a triangle, mark both inputs and bring feedback back to the actual summing node. Keep coupling capacitors inline and show the DC bias path. Put an LDO's input and output capacitors on their corresponding sides. Draw a transistor's control, load and return paths in context.
- Group bypass capacitors by rail and consuming device. Preserve voltage annotations, local returns and relevant placement notes. For a large MCU, organize functional banks by interface with actual numbered pins.
- Route short signals explicitly. Label rails and true boundaries. Preserve important local names on continuous wires. Avoid hiding the feedback path behind two labels. Use a dot at every branch and avoid four-way crossings.
- Keep connector contact numbers, switch commons, normal states and polarity visible. Mark mechanical linkage separately from electrical wires. Show unused pins deliberately.
- For a second review, ask someone to trace an input through to its destination, locate the gain-setting pair and identify the mute state. Note wrong turns and elapsed time.

## Drawing helper

Install `sexpdata==1.0.2` for drawing only. Use [hush.py](../examples/hush.py) as an example of an explicit placement recipe. It expects the original HUSH A0 source, which is separate from this repository.

```sh
python -m pip install sexpdata==1.0.2
python examples/hush.py /path/to/HUSH.kicad_sch review-copy
cp -R /path/to/HUSH.pretty /path/to/fp-lib-table review-copy/
python scripts/review.py /path/to/HUSH.kicad_sch review-copy/HUSH.kicad_sch --out results
```

Use a new recipe for each board. Coordinates are absolute grid steps of 1.27 mm, increasing right and down. The helper accepts flat single-unit projects with simple references and standard property order. It rejects hierarchical sheets, mirrored instances and repeated references. Power symbols with special references require native editing. Review the source for unsupported features before using it.

| Operation | Meaning |
|---|---|
| Drawing(source) | Load the component inventory from a trusted schematic copy |
| rc(ref, x, y, v=False, flip=False) | Draw a two-pin resistor or capacitor. Pin 1 starts four steps left or above. Flip reverses numbering |
| line, box, pin | Accumulate symbol graphics and numbered connection points |
| finish(ref, x, y, tx, ty, vx, vy) | Commit the pending symbol at its anchor and place its reference and value |
| wire, dot, tag | Draw connected segments, junctions and local labels. Split the through wire at each branch |
| ground | Draw a GND label with return graphics. Only use for a net actually called GND |
| save(folder) | Write a new schematic and review symbol library, copying the project settings when present |

This helper rebuilds the sheet with passive custom pins. It omits original wires, notes, labels and graphics unless explicitly recreated. Some text and ground graphics are independent of symbols. Check visual pin labels against the source and rerender after moving anything. The HUSH project retained 39 components and all 55 exported groups including 25 isolated pins. Its new export changed 51 names including automatic names for isolated pins. The result is a reading aid. Zero ERC errors on passive pins is weak evidence.
