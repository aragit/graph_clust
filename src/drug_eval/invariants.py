"""Hard deterministic invariants for the v4 deliverables."""

from pathlib import Path

import pandas as pd

TOTAL_ROWS = 59368
REPORT_FLAG = "tamin_generic_code_registry_fallback: disabled"
CODE_00270 = "00270"
TRUE_VALUES = {"1", "true", "yes", "y", "t"}
NONCLINICAL_CATEGORIES = {"cleaning_product", "food"}


def _read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def _truth(series):
    return series.fillna("").astype(str).str.strip().str.casefold().isin(TRUE_VALUES)


def _categories(series):
    return series.fillna("").astype(str).str.strip().str.casefold()


def evaluate_frames(
    mapping,
    master,
    variant=None,
    oos=None,
    report_text="",
    expected_total=TOTAL_ROWS,
):
    """Evaluate in-memory mapping/master frames and return a JSON report.

    ``variant`` and ``oos`` are accepted for compatibility but intentionally
    ignored: this step only evaluates mapping/master invariants.
    """
    failed = []
    codes = mapping["tamin_wsSrvCode"]
    codes_as_text = codes.fillna("").astype(str)
    unique_codes = int(codes.nunique(dropna=False))

    sizes = pd.to_numeric(
        master.drop_duplicates("canonical_id", keep="first")
        .set_index("canonical_id")["cluster_size"],
        errors="coerce",
    )
    counts = mapping.groupby("canonical_id", dropna=False).size()
    all_ids = sizes.index.union(counts.index)
    declared = sizes.reindex(all_ids)
    observed = counts.reindex(all_ids, fill_value=0)
    cluster_mismatches = declared.isna() | (declared != observed)

    metrics = {
        "mapping_rows": int(len(mapping)),
        "unique_source_codes": unique_codes,
        "master_canonicals": int(master["canonical_id"].nunique(dropna=False)),
        "master_cluster_size_total": int(sizes.sum()),
        "conservation_delta": int(len(mapping) - expected_total),
        "missing_master_canonicals": 0,
        "cluster_size_mismatches": int(cluster_mismatches.sum()),
        "duplicate_master_canonicals": int(master["canonical_id"].duplicated().sum()),
        "mixed_category_canonicals": 0,
        "searchable_nonclinical_rows": 0,
        "code_00270_present": bool((codes_as_text == CODE_00270).any()),
    }

    if len(mapping) != expected_total:
        failed.append(
            f"conservation: mapping rows {len(mapping)} != {expected_total}"
        )
    if unique_codes != expected_total:
        failed.append(
            f"conservation: unique tamin_wsSrvCode count {unique_codes} != {expected_total}"
        )
    if not codes.map(lambda value: isinstance(value, str)).all():
        failed.append("tamin_wsSrvCode must contain strings only")
    if metrics["master_cluster_size_total"] != len(mapping):
        failed.append(
            "conservation: master cluster_size total "
            f"{metrics['master_cluster_size_total']} != mapping rows {len(mapping)}"
        )
    if metrics["duplicate_master_canonicals"]:
        failed.append(
            "duplicate canonical_id rows in master: "
            f"{metrics['duplicate_master_canonicals']}"
        )

    missing = sorted(set(mapping["canonical_id"]) - set(master["canonical_id"]))
    metrics["missing_master_canonicals"] = len(missing)
    if missing:
        failed.append(f"mapping canonical_ids missing from master: {len(missing)}")

    if metrics["cluster_size_mismatches"]:
        failed.append(
            f"cluster_size mismatches: {metrics['cluster_size_mismatches']}"
        )

    mixed = mapping.groupby("canonical_id", dropna=False)["category"].nunique()
    mixed_count = int((mixed > 1).sum())
    metrics["mixed_category_canonicals"] = mixed_count
    if mixed_count:
        failed.append(f"mixed-category canonicals: {mixed_count}")

    nonclinical = _categories(mapping["category"]).isin(NONCLINICAL_CATEGORIES)
    searchable = _truth(mapping["is_searchable"])
    nonclinical_count = int((nonclinical & searchable).sum())
    metrics["searchable_nonclinical_rows"] = nonclinical_count
    if nonclinical_count:
        failed.append(
            f"cleaning_product/food rows marked searchable: {nonclinical_count}"
        )

    if REPORT_FLAG not in str(report_text):
        failed.append(f"report.md missing required line: {REPORT_FLAG}")

    stripped = codes_as_text.str.strip()
    hits = codes[stripped == CODE_00270]
    if len(hits):
        if not hits.map(lambda value: value == CODE_00270).all():
            failed.append("code 00270 is no longer the zero-padded string 00270")
    elif (stripped == "270").any():
        failed.append("code 00270 lost its leading zero (found 270)")

    return {"passed": not failed, "failed": failed, "metrics": metrics}


def evaluate_out_dir(out_dir, expected_total=TOTAL_ROWS):
    """Load mapping/master/report only and evaluate their invariants."""
    out_dir = Path(out_dir)
    mapping = _read(out_dir / "mapping.csv")
    master = _read(out_dir / "master.csv")
    report_path = out_dir / "report.md"
    report_text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    return evaluate_frames(
        mapping,
        master,
        report_text=report_text,
        expected_total=expected_total,
    )
