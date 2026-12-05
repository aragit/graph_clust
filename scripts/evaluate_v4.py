#!/usr/bin/env python3
"""Run deterministic v4 invariants and scope/registry metrics."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from drug_eval.invariants import TOTAL_ROWS, evaluate_out_dir  # noqa: E402
from drug_eval.registry_coverage import build_registry_metrics  # noqa: E402
from drug_eval.scope_metrics import build_scope_metrics  # noqa: E402


def _summary(inv, scope, registry, pair=None):
    metrics = inv["metrics"]
    by_category = ", ".join(
        f"{name}={count}" for name, count in scope["searchable_by_category"].items()
    )
    lines = [
        "# v4 invariants and metrics",
        "",
        "## Invariants",
        "",
        f"- Result: **{'PASS' if inv['passed'] else 'FAIL'}**",
        f"- Mapping rows: {metrics['mapping_rows']}",
        f"- Unique source codes: {metrics['unique_source_codes']}",
        f"- Master canonicals: {metrics['master_canonicals']}",
        f"- Master cluster_size total: {metrics['master_cluster_size_total']}",
        f"- Missing master canonicals: {metrics['missing_master_canonicals']}",
        f"- Cluster size mismatches: {metrics['cluster_size_mismatches']}",
        f"- Mixed-category canonicals: {metrics['mixed_category_canonicals']}",
        "- Searchable cleaning/food rows: "
        f"{metrics['searchable_nonclinical_rows']}",
        f"- Failed checks: {len(inv['failed'])}",
    ]
    for failure in inv["failed"]:
        lines.append(f"  - {failure}")

    lines += [
        "",
        "## Scope metrics",
        "",
        f"- Searchable by category: {by_category}",
        f"- Cleaning/food searchable: {scope['cleaning_food_searchable']}",
        f"- Softener-brand searchable: {scope['softener_brand_searchable_count']}",
        "",
        "## Registry metrics",
        "",
        "- Mapping rows with registry code: "
        f"{registry['mapping_rows_with_registry_code']}/"
        f"{registry['mapping_rows']} "
        f"({registry['mapping_registry_match_pct']}%)",
        "- Master concepts with registry code: "
        f"{registry['master_concepts_with_registry_match']}/"
        f"{registry['master_concepts']} "
        f"({registry['master_registry_match_pct']}%)",
    ]
    if pair is not None:
        lines += [
            "",
            "## Pair audit",
            "",
            f"- Hard gates passed: **{pair['passed_hard_gates']}**",
            f"- Hard failures: {len(pair['hard_failures'])}",
            f"- Review queue rows: {pair['queue_rows']} (cap {pair['queue_cap']})",
            f"- Queue: `{pair['queue_path']}`",
        ]
        for failure in pair["hard_failures"]:
            lines.append(f"  - {failure}")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="out_v4", help="read-only deliverable directory")
    parser.add_argument("--eval-dir", default="out_eval", help="evaluation output directory")
    parser.add_argument("--expected-total", type=int, default=TOTAL_ROWS)
    parser.add_argument(
        "--pairs",
        action="store_true",
        help="run grouped pair audit and write pair_review_queue.csv",
    )
    args = parser.parse_args(argv)

    out_dir = Path(args.out)
    eval_dir = Path(args.eval_dir)
    eval_dir.mkdir(parents=True, exist_ok=True)

    invariants = evaluate_out_dir(out_dir, expected_total=args.expected_total)
    scope = build_scope_metrics(out_dir, eval_dir)
    registry = build_registry_metrics(out_dir, eval_dir)

    pair = None
    if args.pairs:
        from drug_eval.pair_audit import build_pair_audit

        pair = build_pair_audit(out_dir, eval_dir)

    summary = _summary(invariants, scope, registry, pair=pair)

    (eval_dir / "invariants.json").write_text(
        json.dumps(invariants, indent=2), encoding="utf-8"
    )
    (eval_dir / "SUMMARY.md").write_text(summary, encoding="utf-8")
    print(summary)

    passed = invariants["passed"] and scope["cleaning_food_searchable"] == 0
    if pair is not None:
        passed = passed and pair["passed_hard_gates"]
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
