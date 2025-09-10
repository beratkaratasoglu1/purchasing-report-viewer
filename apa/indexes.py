# apa/indexes.py
from __future__ import annotations
import pandas as pd
from typing import Dict, List

def build_indexes(df: pd.DataFrame) -> dict:
    # groupby.indices: dict(material_id -> numpy array of row positions)
    by_id: Dict[str, List[int]] = df.groupby("material_id", dropna=False).indices if "material_id" in df.columns else {}

    # pre-lowercase copies for cheap text search (built once)
    lower = {}
    for col in ("material_id", "material", "material_variant", "category", "supplier", "color"):
        if col in df.columns:
            s = df[col].astype(str)
            lower[col] = s.str.lower()

    # sorted unique ids (fast prefix via binary-search; fallback is fine too)
    ids_sorted = sorted([x for x in (df["material_id"].dropna().astype(str).unique().tolist() if "material_id" in df.columns else [])])

    return {"by_id": by_id, "lower": lower, "ids_sorted": ids_sorted}
