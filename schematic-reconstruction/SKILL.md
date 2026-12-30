---
name: schematic-reconstruction
description: Redraw label-heavy KiCad schematics as readable circuit review copies, trace signal flow, render pages and compare KiCad-exported pin connectivity against the original. Use for schematic cleanup, review or reconstruction.
---

# Schematic reconstruction

Keep the authoritative project untouched. Make a separate review drawing. An agent chooses the circuit organization and writes a layout recipe. The scripts handle geometry, export and comparison. There is no automatic topology classifier.

## 1. Capture the baseline

Run commands from this folder with Python 3.9+ and KiCad CLI (tested with 10.0.8). Work on a copy with its local libraries. Use fresh output paths on each run.

```sh
python scripts/review.py /path/to/source.kicad_sch --out baseline
```

Read inventory.json, the PDF and ERC report. Map every reference to a block. Trace from ports inward using the actual pin numbers. Identify supply domains, returns, feedback, protection, unused pins and boundary signals. Record uncertainties. Never infer pin polarity from position alone.

## 2. Plan and draw

Read [the drafting guide](references/drafting.md). Sketch the page order and signal paths before placing symbols. Prefer original library symbols and electrical pin types. Preserve identifiers, values, footprint assignments, DNP status and no-connect intent. Keep net names that carry design rules or external interfaces. Account for every component, including mounting holes.

For supported flat boards, use the [drawing helper and example](references/drafting.md#drawing-helper) if a custom review view is useful. For hierarchy or multi-unit parts, edit a separate native KiCad project with its sheet structure intact. Do not flatten repeated sheets by filename. Stop if instance identity cannot be resolved.

## 3. Check and iterate

```sh
python scripts/review.py /path/to/source.kicad_sch /path/to/redraw.kicad_sch --out evidence
python scripts/test_review.py
```

Inspect both PDFs visually, at page scale and zoomed into every block. Follow at least one complete signal path per channel and each supply return. Fix crossings, obscured pins, ambiguous junctions, detached labels and misleading symbols. Regenerate the evidence after each edit.

An exit code of 1 flags structural differences. Other execution failures also block acceptance. Read comparison.json for lost and gained pin groups, changed parts, renamed nets and changed electrical types. Resolve every structural mismatch before presenting a match. Use `--strict` to fail on names and pin types too. Review ERC reports separately. A successful comparison does not gate ERC.

## 4. Hand off

Provide the review PDF, isolated editable project with required libraries, comparison, ERC findings and remaining uncertainties. Identify any relaxed pin types, renamed nets and input limitations. Never update a production PCB from this review output.

The comparison covers XML-exported references, values, footprints and sets of (reference, pin) terminals, including singleton groups. It does not verify missing information in both exports, explicit no-connect markers, assembly flags, net classes, hidden fields, graphical meaning, component ratings or operation. Inspect those independently. XML files can be compared directly without KiCad, skipping rendering and ERC.

See the [earlier browser experiment](../design-review-demo/README.md) for the separate Schematizer approach.
