#!/usr/bin/env python
"""
unsmry_to_csv.py
----------------
Convert an OPM/Eclipse UNSMRY file to the CSV format expected by pythermonomics.

Required columns:
    DATES, YEARS, FPR,
    WBHP:<well>, WSTAT:<well>, WTICHEA:<well>, WTPCHEA:<well>,
    WWIR:<well>,  WWIT:<well>,  WWPR:<well>,   WWPT:<well>

Usage:
    python unsmry_to_csv.py -s <path/to/MODEL.UNSMRY> -o <output.csv>
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
from resdata.summary import Summary

FIELD_KEYWORDS = ["FPR"]
WELL_KEYWORDS = [
    "WBHP",
    "WSTAT",
    "WTICHEA",
    "WTPCHEA",
    "WWIR",
    "WWIT",
    "WWPR",
    "WWPT",
]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert UNSMRY to pythermonomics CSV format"
    )
    parser.add_argument(
        "-s", "--summary",
        required=True,
        help="Path to the UNSMRY file (or base name without extension)",
    )
    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Path for the output CSV file",
    )
    return parser.parse_args(argv)


def unsmry_to_csv(summary_path: str, output_path: str) -> None:
    # Accept either the .UNSMRY file or the base name
    base = str(summary_path)
    if base.upper().endswith(".UNSMRY"):
        base = base[: -len(".UNSMRY")]

    smry = Summary(base)

    available = set(smry.keys())

    # ── DATES and YEARS ────────────────────────────────────────────────────────
    dates = smry.dates  # list of datetime objects
    rows = {"DATES": [str(d) for d in dates]}

    if "YEARS" in available:
        rows["YEARS"] = list(smry.numpy_vector("YEARS"))
    else:
        start = dates[0]
        rows["YEARS"] = [(d - start).total_seconds() / (365.25 * 86400) for d in dates]

    # ── Field keywords ─────────────────────────────────────────────────────────
    for kw in FIELD_KEYWORDS:
        if kw in available:
            rows[kw] = list(smry.numpy_vector(kw))
        else:
            print(f"WARNING: '{kw}' not found in summary – filling with NaN", file=sys.stderr)
            rows[kw] = [float("nan")] * len(dates)

    # ── Well keywords ──────────────────────────────────────────────────────────
    well_keys = [k for k in available if ":" in k and k.split(":")[0] in WELL_KEYWORDS]
    missing = []
    for kw in WELL_KEYWORDS:
        keyed = [k for k in well_keys if k.startswith(f"{kw}:")]
        if not keyed:
            missing.append(kw)
    if missing:
        print(f"WARNING: missing well keywords: {missing}", file=sys.stderr)

    for key in sorted(well_keys):
        rows[key] = list(smry.numpy_vector(key))

    df = pd.DataFrame(rows)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Written {len(df)} rows to {output_path}")


def main():
    args = parse_args()
    unsmry_to_csv(args.summary, args.output)


if __name__ == "__main__":
    main()
