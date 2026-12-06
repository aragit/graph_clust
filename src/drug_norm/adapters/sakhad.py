"""Sakhad adapter: read Sakhad-drugs.xlsx and emit common schema records."""

from __future__ import annotations

import pandas as pd
from pathlib import Path

from drug_norm.schema import coerce_record, REQUIRED_KEYS

DEFAULT_SAKHAD = Path("Sakhad-drugs.xlsx")

#: Persian header → internal key mapping
_SAKHAD_COL_MAP = {
    "کد ملی دارو (IRC/nationalNumber)": "raw_code",
    "نام کامل": "raw_name",
    "کد ملی والد (ژنریک)": "parent_code",
    "نام والد": "parent_name",
    "کد شکل دارویی": "form_code",
    "کد پوشش (isCovered)": "coverage_code",
    "وضعیت پوشش": "coverage_status",
}


def _load_xlsx(sakhad_path: Path) -> pd.DataFrame:
    """Read Sakhad Excel file, forcing all code-like columns to str dtype."""
    df = pd.read_excel(sakhad_path, dtype=str, keep_default_na=False)
    # Coerce every column to str so leading zeros are preserved
    for col in df.columns:
        df[col] = df[col].astype(str)
    return df


def load(sakhad_path: str | Path | None = None) -> list[dict]:
    """Load Sakhad rows and emit common schema records with ``source="sakhad"``.

    Parameters
    ----------
    sakhad_path : path-like or None
        Path to ``Sakhad-drugs.xlsx``.  Defaults to ``Sakhad-drugs.xlsx`` at project root.

    Returns
    -------
    list[dict]
        Records conforming to :mod:`drug_norm.schema.REQUIRED_KEYS`.
    """
    path = Path(sakhad_path) if sakhad_path else DEFAULT_SAKHAD
    df = _load_xlsx(path)
    records: list[dict] = []
    for _, row in df.iterrows():
        raw_code = str(row.get("کد ملی دارو (IRC/nationalNumber)", "")).strip()
        raw_name = str(row.get("نام کامل", "")).strip()
        parent_code = str(row.get("کد ملی والد (ژنریک)", "")).strip()
        parent_name = str(row.get("نام والد", "")).strip()
        form_code = str(row.get("کد شکل Daruei", "")).strip()
        coverage_code = str(row.get("کدCoverage (isCovered)", "")).strip()
        coverage_status = str(row.get("وضعیت پوشش", "")).strip()
        raw_record = {
            "source": "sakhad",
            "raw_code": raw_code,
            "raw_name": raw_name,
            "parent_code": parent_code,
            "parent_name": parent_name,
            "form_code": form_code,
            "coverage_code": coverage_code,
            "coverage_status": coverage_status,
            "extra": {},
        }
        records.append(coerce_record(raw_record))
    return records
