#!/usr/bin/env python3
"""Thin CLI for the deterministic v4 canonical re-seed."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from drug_norm.reseed import build_reseed  # noqa: E402

EXPECTED_CONSERVATION = 59368


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="out_v4", help="output directory")
    parser.add_argument("--source", choices=["tamin", "sakhad"], default="tamin",
                        help="data source (default: tamin)")
    parser.add_argument("--input", help="path to input data (tamin.csv.gz or Sakhad-drugs.xlsx)")
    parser.add_argument("--registry", help="path to the 26.pdf registry")
    parser.add_argument("--mapping", help="path to drug_mapping.csv")
    parser.add_argument("--oos", help="path to out_of_scope_register.csv")
    args = parser.parse_args(argv)

    if args.source == "sakhad":
        raise SystemExit(
            "Sakhad reseed not fully wired; adapter+config present; identity wiring next phase"
        )

    # --source tamin: existing behaviour unchanged
    kwargs = {"out_dir": Path(args.out)}
    if args.input:
        kwargs["tamin_path"] = Path(args.input)
    if args.registry:
        kwargs["registry_path"] = Path(args.registry)
    if args.mapping:
        kwargs["mapping_path"] = Path(args.mapping)
    if args.oos:
        kwargs["oos_path"] = Path(args.oos)

    result = build_reseed(**kwargs)
    mapping = result["mapping"]
    master = result["master"]
    variant = result["variant"]
    oos = result["oos"]

    input_mapping_rows = int(result.get("input_mapping_rows", 0))
    input_oos_rows = int(result.get("input_oos_rows", 0))
    input_rows = input_mapping_rows + input_oos_rows
    output_rows = len(mapping)
    conservation_delta = input_rows - output_rows
    mixed_category = int(
        mapping.groupby("canonical_id")["category"].nunique().gt(1).sum()
    )

    print(f"input mapping rows: {input_mapping_rows}")
    print(f"input oos rows: {input_oos_rows}")
    print(f"mapping rows: {len(mapping)}")
    print(f"master canonicals: {len(master)}")
    print(f"variant rows: {len(variant)}")
    print(f"oos rows: {len(oos)}")
    print(f"conservation: {input_rows}")
    print(f"conservation delta: {conservation_delta}")
    print("tamin_generic_code_registry_fallback: disabled")
    print(f"mixed_category_canonicals: {mixed_category}")

    failed = False
    if input_rows != EXPECTED_CONSERVATION or conservation_delta != 0:
        print(
            "ERROR: conservation "
            f"input={input_rows} output={output_rows} delta={conservation_delta} "
            f"expected={EXPECTED_CONSERVATION}",
            file=sys.stderr,
        )
        failed = True
    if mixed_category != 0:
        print(
            f"ERROR: mixed-category canonicals {mixed_category} != 0",
            file=sys.stderr,
        )
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
