"""Scope-boundary metrics for a v4 deliverable directory."""

import json
from pathlib import Path

import pandas as pd

TRUE_VALUES = {"1", "true", "yes", "y", "t"}
NONCLINICAL_CATEGORIES = {"cleaning_product", "food"}
PROMOTED_KEYWORDS = (
    "PRENATAL", "OMEGA", "VITAMIN", "FOLIC", "IRON", "OSTOMY", "STOMA",
    "COLOSTOMY", "ILEOSTOMY", "UROSTOMY", "TEST STRIP", "INSULIN NEEDLE",
    "NEEDLE", "SYRINGE", "MEMBRANEBLUE", "MEMBRANE BLUE", "SIL-5000",
    "SIL 5000", "DEFLUX", "HYALGAN",
)
FABRIC_BRANDS = ("ANITAL", "SOFTLAN", "ZOTAS", "NATAWEST", "FAKHER SHIMI")


def _read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def _truth(series):
    return series.fillna("").astype(str).str.strip().str.casefold().isin(TRUE_VALUES)


def _keyword_mask(names, keywords):
    mask = pd.Series(False, index=names.index)
    for keyword in keywords:
        mask |= names.str.contains(keyword, regex=False, na=False)
    return mask


def build_scope_metrics(out_dir, eval_dir):
    out_dir = Path(out_dir)
    eval_dir = Path(eval_dir)
    eval_dir.mkdir(parents=True, exist_ok=True)

    mapping = _read(out_dir / "mapping.csv")
    searchable = _truth(mapping["is_searchable"])
    category = mapping["category"].fillna("").astype(str).str.strip()
    if "raw_tamin_name" in mapping:
        name_upper = mapping["raw_tamin_name"].fillna("").astype(str).str.upper()
    else:
        name_upper = pd.Series("", index=mapping.index, dtype=str)

    searchable_by_category = {
        str(key): int(value)
        for key, value in (
            mapping.loc[searchable, "category"].value_counts().sort_index().items()
        )
    }
    cleaning_food_searchable = int(
        (category.isin(NONCLINICAL_CATEGORIES) & searchable).sum()
    )
    hidden_cleaners = int(((category == "cleaning_product") & ~searchable).sum())
    hidden_beauty = int(((category == "cosmetic") & ~searchable).sum())

    promoted_still_hidden = int(
        (
            _keyword_mask(name_upper, PROMOTED_KEYWORDS)
            & ~searchable
            & category.isin(["supplement", "device"])
        ).sum()
    )

    brand_mask = _keyword_mask(name_upper, FABRIC_BRANDS)
    softener_brand_searchable = int((brand_mask & searchable).sum())

    result = {
        "mapping_rows": int(len(mapping)),
        "searchable_by_category": searchable_by_category,
        "cleaning_food_searchable": cleaning_food_searchable,
        "cleaning_food_searchable_count": cleaning_food_searchable,
        "softener_brand_searchable_count": softener_brand_searchable,
        "fabric_softener_brand_searchable": softener_brand_searchable,
        "fabric_softener_brand_residual_searchable": softener_brand_searchable,
        "fabric_softener_brand_searchable_codes": mapping.loc[
            brand_mask & searchable, "tamin_wsSrvCode"
        ].tolist(),
        "hidden_cleaners": hidden_cleaners,
        "hidden_beauty_cosmetics": hidden_beauty,
        "promoted_device_supplement_keywords_still_hidden": promoted_still_hidden,
    }
    (eval_dir / "scope_metrics.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    return result
