# BOM review · 29 December 2026

Start with Queue.csv. SEARCH needs a part or a requirement. REVIEW has a lead with an unresolved attribute. SCREEN means the candidate met basic nominal, package, tolerance and rating comparisons. All three require engineering review. No purchase or release is authorized. Positions.csv preserves the per-reference observations including exclusions. The two board CSVs are subsets. To regenerate the grouped queue with the separate 0BSD script, run `python bom_queue.py Positions.csv Queue.csv`. The script flags absent originals explicitly in REVIEW rows.

## How to use

1. Keep fitted originals by default. Filter for unavailable positions using your supplier data. These tests considered every purchasing position because no shortage list was supplied. No live inventory, price, lead time, lifecycle or manufacturer approval sweep was performed.
2. Resolve SEARCH first. Confirm constraints before finding a part. Review candidate links and the stated attribute for REVIEW. Each candidate is considered individually with other components unchanged. Where a role differs, review each role even for a shared part number.
3. For SCREEN, check application requirements in the reason field, including interactions when changing multiple parts. Verify actual package drawings, suffixes, supplier stock and ratings at operating conditions. Keep the original and alternate columns separate until signoff.

## Counts and limits

TinyTapeout 4/5 PRELIM 1.0.4 has 150 references. Exclude 17 board features or DNP positions and J4, the composite represented by J16/J18. Assume both headers are bought. Of 125 positions with original identifiers, 95 leads came from listed alternatives and 24 from catalog research. Seven additional catalog leads fill blank originals. Of 33 distinct original identifiers, 27 have leads. 92 of the 125 pass the basic screen. Previously recorded tests apply only to unchanged suggestions. L1 is a catalog comparison, L2 a limited calculation, L3-SIM a limited simulation. DC-only and pair-only checks do not establish full behavior. New selections have no inherited simulation credit.

ColdFire 5213 + Xilinx rev 0 has 160 references and no original manufacturer numbers. 132 leads are provisional sourcing options. Nominal resistor and capacitor ratings are candidate properties. Original required ratings are unknown. Trial budgets do not establish design faults. Literal pad/net differences can include naming differences. Confirm assembly options, especially transceivers. Check https://www.ti.com/lit/ds/symlink/max202.pdf and https://www.nxp.com/docs/en/data-sheet/PCA82C251.pdf.

## Rights and sources

These editable CSV reports contain derived board information and newly researched catalog references. Modified 29 December 2026 by extracting fields and adding proposed parts and flags. The external product pages and datasheets retain their own terms. No vendor documents or third-party programs are bundled. Source package https://deb.debian.org/debian/pool/main/k/kicad/kicad-demos_9.0.2+dfsg-1_all.deb (Debian upstream copyright file, demos/* and demos/tiny_tapeout/*).

- TinyTapeout demo © 2024 KiCad Developers, Apache 2.0. See Apache-2.0.txt.
- ColdFire demo © 1992–2017 KiCad Developers, GPL version 2 or later. See GPL-2.txt. Retain applicable board terms when sharing derived material. The independent queue script is separate.

## Repository license check

Top-level licenses checked for purpose restrictions. These are options, not dependencies. Commercial use is allowed under MIT, BSD-3-Clause and Apache-2.0 subject to their terms, including applicable notice and attribution conditions. Review component-specific licenses and dependencies if integrating.

- MIT — https://github.com/atopile/atopile , https://github.com/aklofas/kicad-happy , https://github.com/rveen/fitcalc
- BSD-3-Clause — https://github.com/BerkeleyHCI/PolymorphicBlocks , https://github.com/networkx/networkx
- Apache-2.0 — https://github.com/IntelligentElectron/universal-netlist
- Excluded for lack of a verified license grant — https://github.com/juned-pinjari/KiCad-Circuit-Structure-Extractor
