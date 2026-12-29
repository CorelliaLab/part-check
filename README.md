# part-check

Screen PCB component alternatives and group unresolved requirements for engineering review. Original part numbers stay intact. Every proposed change remains blocked until reviewed.

[Review queue](practical/results/Queue.csv) · [TinyTapeout](practical/results/TinyTapeout.csv) · [ColdFire](practical/results/ColdFire.csv) · [Methods, sources and licensing](practical/results/README.md)

## Run the two examples

From this directory with Python 3.9 or newer, run the following commands. They regenerate local reports without network calls, API keys or model tokens.

```sh
python budget/budget.py budget/tt
python budget/budget.py budget/cold
python -m practical.run
```

The margin checks use provisional limits in [policy.json](budget/policy.json). The forward calculation evaluates operating corners and the inverse calculation bounds acceptable resistor values for supported roles. The final report uses a curated catalog, recorded comparisons and board-specific rules. It does not automatically search distributors, check stock or certify a complete set of simultaneous changes.

| Board | Purchasing positions | Basic screen | Lead requiring review | Search needed |
| --- | ---: | ---: | ---: | ---: |
| TinyTapeout | 132 | 92 | 34 | 6 |
| ColdFire | 160 | 0 | 132 | 28 |

TinyTapeout has leads for 119 of 125 positions with an original manufacturer part number, covering 27 of 33 unique original numbers. Seven additional leads fill missing identifiers. ColdFire lacks original identifiers, so all its leads are provisional sourcing suggestions. The 292 purchasing positions form 112 review groups.

## Group your own BOM review

```sh
python bom_queue.py practical/results/Positions.csv my_queue.csv
```

Use one row per board and reference with the columns below. Extra fields are preserved and affect grouping. Leave unavailable facts blank.

```csv
board,ref,value,footprint,original,candidate,status,reason,source
Example,R1,10k,0603,,,SEARCH,Confirm tolerance and power rating,
```

- SEARCH means a part number or requirement is missing.
- REVIEW means a lead needs a specific check.
- SCREEN records a limited comparison provided by the caller.
- EXCLUDE removes a non-purchasing feature from the queue.

The queue tool groups existing decisions and flags incomplete records. For a new board, supply your own candidates and evidence. The optional KiCad export helpers in budget require KiCad XML and the pcbnew Python bindings. The practical example mappings are specific to the two included boards.

## Reuse

The original Python code is available under [0BSD](LICENSE). The KiCad example data, derived reports and external catalog material have separate terms. See the [source and license notes](practical/results/README.md) before redistribution. No third-party repository code or vendor datasheets are included.
