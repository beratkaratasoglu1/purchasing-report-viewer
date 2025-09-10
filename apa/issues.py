from __future__ import annotations
import pandas as pd

def detect_issues(df: pd.DataFrame, materials_df: pd.DataFrame | None = None) -> pd.DataFrame:
    rows = []
    if materials_df is not None and not materials_df.empty:
        known = set(materials_df["material_id"].astype(str))
        for _, r in df.iterrows():
            mid = str(r.get("material_id", "")).strip()
            if mid and mid not in known:
                rows.append({"material_id": mid, "issue": "material_id not in materials.csv"})
        # material_id mapping to multiple materials in materials.csv
        dup = materials_df.groupby("material_id")["material"].nunique()
        for mid, n in dup.items():
            if n > 1:
                rows.append({"material_id": mid, "issue": f"material_id maps to {n} different materials (materials.csv)"})
    # Missing thresholds, negative stock
    for _, r in df.iterrows():
        if r.get("erp_reorder") is None and r.get("erp_safety") is None:
            rows.append({"material_id": r.get("material_id"), "issue": "Missing thresholds"})
        if r.get("stock") is not None:
            try:
                if float(r["stock"]) < 0:
                    rows.append({"material_id": r.get("material_id"), "issue": "Negative stock"})
            except:
                pass
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["material_id","issue"])
