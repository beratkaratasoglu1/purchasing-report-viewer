# apa/materials.py
from __future__ import annotations
import pandas as pd
from pathlib import Path

def load_materials_from_path(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"materials.csv not found at {path}")
    m = pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    cols = {c.lower(): c for c in m.columns}
    idc = cols.get("material_id") or cols.get("item_code") or list(m.columns)[0]
    mat = cols.get("material")   or cols.get("product")
    cat = cols.get("category")   or cols.get("new_group")
    out = m.rename(columns={idc:"material_id", mat:"material", cat:"category"}).copy()
    return out

def attach_materials(df: pd.DataFrame, materials_df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if materials_df is None or materials_df.empty:
        if "material" not in out.columns:  out["material"] = None
        if "category" not in out.columns:  out["category"] = None
        out["material"]  = out["material"].fillna("Unmapped")
        out["category"]  = out["category"].fillna("Unmapped")
        return out

    m = materials_df.drop_duplicates(subset=["material_id"])
    out = out.merge(m[["material_id","material","category"]], on="material_id", how="left")

    if "material" not in out.columns: 
        out["material"] = None
    if "category" not in out.columns: 
        out["category"] = None
    out["material"] = out["material"].fillna("Unmapped")
    out["category"] = out["category"].fillna("Unmapped")
    return out
