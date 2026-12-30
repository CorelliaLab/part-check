"""Inspect KiCad XML or verify two independent exports. Python 3.9+."""

import argparse
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def read(path):
    root = ET.parse(path).getroot()
    parts, groups, types = {}, {}, {}
    for c in root.findall("./components/comp"):
        ref = c.get("ref")
        if not ref or "?" in ref or ref in parts:
            raise ValueError(f"Missing, ambiguous or repeated reference {ref}")
        parts[ref] = [c.findtext(key, "") for key in ("value", "footprint")]
    for net in root.findall("./nets/net"):
        pins = []
        for node in net.findall("node"):
            key = (node.get("ref"), node.get("pin"))
            if key[0] not in parts or not key[1] or key in types:
                raise ValueError(f"Unknown or repeated terminal {key}")
            types[key] = node.get("pintype", "")
            pins.append(key)
        if not pins:
            raise ValueError("Empty net")
        groups[tuple(sorted(pins))] = net.get("name", "")
    if not parts or not groups:
        raise ValueError("No usable components or nets")
    return parts, groups, types


def describe(groups, keys):
    return [{"name": groups[k], "pins": k} for k in sorted(keys)]


def delta(a, b):
    return [
        [k, a.get(k), b.get(k)]
        for k in sorted(a.keys() | b.keys())
        if a.get(k) != b.get(k)
    ]


def compare(original, redraw):
    parts, nets, types = original
    other, new, new_types = redraw
    common = nets.keys() & new.keys()
    changes = delta(parts, other)
    match = not changes and nets.keys() == new.keys()
    return dict(
        structural_match=match,
        original_components=len(parts),
        original_groups=len(nets),
        matched_groups=len(common),
        component_changes=changes,
        lost=describe(nets, nets.keys() - common),
        gained=describe(new, new.keys() - common),
        renamed=[[nets[k], new[k], k] for k in sorted(common) if nets[k] != new[k]],
        pin_type_changes=delta(types, new_types),
    )


def export(path, folder, stem):
    dest = folder / (stem + ".xml")
    if path.suffix == ".xml":
        return read(path)
    if path.suffix != ".kicad_sch":
        raise ValueError("Supply a KiCad schematic or XML export")

    def run(*args):
        subprocess.run(["kicad-cli", "sch", *args, str(path.resolve())], check=True)

    run("export", "netlist", "--format", "kicadxml", "-o", str(dest))
    run("export", "pdf", "-o", str(folder / (stem + ".pdf")))
    run("erc", "-o", str(folder / (stem + ".rpt")))
    return read(dest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("redraw", type=Path, nargs="?")
    p.add_argument("--out", type=Path, required=True, help="New directory")
    p.add_argument(
        "--strict", action="store_true", help="Fail also on net names or pin types"
    )
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    a = export(args.original, args.out, "original")

    def save(name, obj):
        (args.out / name).write_text(
            json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
        )

    save("inventory.json", dict(parts=a[0], nets=describe(a[1], a[1])))
    if args.redraw:
        result = compare(a, export(args.redraw, args.out, "review"))
        save("comparison.json", result)
        print(
            "Endpoint groups matched",
            result["matched_groups"],
            "/",
            result["original_groups"],
        )
        print("Inspect comparison.json, ERC reports and drawings separately.")
        if not result["structural_match"] or (
            args.strict and (result["renamed"] or result["pin_type_changes"])
        ):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
