# HUSH A0 design review in a browser

The experiment asked whether a reviewer could select one component and see its schematic context, physical location and two purchasing options without searching several files. The first useful interaction was selecting R1, seeing its bias network and then finding the same resistor on the board.

## What ran

| Layer | What the trial used |
|---|---|
| Source | HUSH A0 audio carrier, one KiCad project with Original and Economy purchasing lists |
| KiCad 10.0.8 | XML netlists, ERC, board DRC with schematic parity and two SVG drawings |
| [Schematizer 0.3.0](https://github.com/devbisme/schematizer) | Automatic redraw via a custom intermediate JSON adapter |
| [InteractiveHtmlBom 2.13.0](https://github.com/openscopeproject/InteractiveHtmlBom) | Interactive PCB and BOM generated from the original board |
| Local browser | Custom standalone HTML with inline assets, tested in Chromium |
| [KiCAD Prism](https://github.com/krishna-swaroop/KiCAD-Prism) | Proposed host. No server was deployed. Prism import, permissions, cross-probing and supply connectors remain untested |

The archived files were called **HUSH-Review.html** and **HUSH-Trial.zip**. They are separate from this public note. The later manually planned [wired reconstruction](../schematic-reconstruction/SKILL.md) is a different experiment.

## Rebuilding the prototype

1. Copy the original KiCad project and libraries. Archive both BOM CSVs. Run KiCad checks under that project's settings. The baseline returned zero ERC, DRC, unconnected and schematic parity findings.
2. Export XML and join its (reference, pin) endpoints to embedded symbol graphics and pin coordinates in the schematic. Build a version 1 `skidl-generic-netlist` document with symbols, components and nets. Include no-connects and per-pin orientation. The adapter assumed a single sheet and single-unit parts. KiCad XML alone lacks the drawing geometry.
3. Generate an independent schematic. The first attempt preserved values and footprints while matching only **32 of 55** original endpoint groups. Inspect the mismatch report before judging appearance. In this particular review copy the adapter shifted off-grid pin Y positions by 0.635 mm to align them with the routing grid. It routed GND under a temporary unused alias and restored GND before comparison. These adjustments are specific to this input.
4. Run the following commands with the adapted JSON and original project. Restore the matching project settings and local library tables for the review export. The example assumes the temporary alias has been restored before verification.

```sh
kicad-cli pcb drc --schematic-parity -o board.rpt HUSH.kicad_pcb
schematizer HUSH.json -t kicad10 -o redraw --seed 42 --no-power-symbols --auto-stub 6 --tries 2
# Restore any temporary alias, project settings and libraries here.
python ../schematic-reconstruction/scripts/review.py HUSH.kicad_sch redraw/schematic.kicad_sch --out evidence
kicad-cli sch export svg -o original-svg HUSH.kicad_sch
kicad-cli sch export svg -o review-svg redraw/schematic.kicad_sch
INTERACTIVE_HTML_BOM_NO_DISPLAY=1 generate_interactive_bom --no-browser --include-tracks --include-nets --checkboxes "Identity,Package,Reviewed" HUSH.kicad_pcb
```

Use a Python environment with KiCad's pcbnew bindings for iBOM. The JSON adapter and HTML assembly were custom to the session. These commands document the stages and require those intermediate inputs.

## Features worth keeping

- **Schematics** showed two independent SVGs on canvases. A shared reference selector and next/previous buttons centered each drawing on its own text coordinates. An orange circle marked the reference. Each view allowed panning, with common zoom and fit controls. The position lookup depended on unique SVG text labels. For repeated sheets, index by instance path and symbol identity.
- **BOM review** expanded comma-separated Designator cells, joined both lists to the design by reference and showed each comment and LCSC code. Changed codes came first. Selecting a row opened its schematic context. Both purchasing lists covered the same 30 references. Nineteen resistors changed codes. Nine other references were outside both lists. The two lists describe one PCB. A code change does not establish suitability.
- **PCB + iBOM** embedded the generated HTML in a local frame. On entry the host filled the reference lookup and dispatched an input event. Show all cleared the filter. This was one-way selection and depended on the iBOM DOM. Its three checkbox columns were independent of the host's Seen checkboxes.
- **Checks** summarized the evidence and limitations. The host exported and restored JSON containing the board name and reviewed references. A checkmark only meant seen. Before relying on saved decisions, bind them to revision, variant, input digests and affected circuitry. Reject ambiguous matches and stale imports.
- Browser smoke checks covered the schematic pair, checking a BOM row, filtering iBOM to R1 and restoring the board list. Supplier lookup, functional validation, manufacturing checks and durable approval storage were outside this trial.

## What failed and where to resume

After the corrections, all 39 reference/value/footprint records and all 55 endpoint groups matched, including 25 singletons. Fourteen net names changed after removing leading slashes. ERC reported 39 symbol-library mismatch warnings and zero errors. The redraw still used 71 global labels, including 21 for ground. The reviewer found it only marginally easier to read.

Keep the original project as the board authority. Try [Prism's BOM selection](https://krishna-swaroop.github.io/KiCAD-Prism/use/variants-and-bom/) and [Assembly Assistant](https://krishna-swaroop.github.io/KiCAD-Prism/use/viewing-designs/) with the original board and generated iBOM first. Test whether R1 and U2 stay selected across views. Then compare the separate wired drawing as a read-only companion. Avoid interpreting a regenerated drawing as an electrical revision. Time how long it takes a reviewer to trace a bias path and locate a changed resistor. Verify that changing one supplier code invalidates the corresponding decision.
