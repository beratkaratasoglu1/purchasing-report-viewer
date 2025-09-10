from __future__ import annotations
import pandas as pd
from pathlib import Path

def load_colors_from_path(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()  # optional
    return pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)
