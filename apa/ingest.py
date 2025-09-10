# apa/ingest.py
from __future__ import annotations
import pandas as pd

APP_COLUMNS = [
    "material_id","material","material_variant","category","supplier","lead_time_days",
    "stock","open_orders","total","erp_reorder","erp_safety",
    "flag_reorder","flag_safety","final_flag",
    "color","width_mm","unit","abc_class"
]

def _pick(*names, df: pd.DataFrame):
    for n in names:
        if n in df.columns:
            return n
    return None

def _to_float(x):
    if pd.isna(x):
        return None
    s = str(x).strip()
    # EU sayıları: '1.234,56' -> '1234.56'
    s = s.replace('.', '').replace(',', '.') if s.count(',') and s.count('.') else s
    try:
        return float(s)
    except:
        try:
            return float(str(x).replace(',', '.'))
        except:
            return None

def read_erp_excel(fp) -> pd.DataFrame:
    df_raw = pd.read_excel(fp, sheet_name=0, dtype=str)
    df = df_raw.copy()

    item_col     = _pick("Item","Item.1","Kodu","Kod","material_id","Malzeme Kodu", df=df)
    name_col     = _pick("Description","item_name","Açıklama","Aciklama","material_variant", df=df)
    supplier_col = _pick("Firma","Firma2","Firma3","Supplier","Supplier_Code","supplier", df=df)
    lt_col       = _pick("L/T","LT","lead_time_days","L_T", df=df)
    stock_col    = _pick(".Dep_Bakiyesi","Depo Bakiyesi","Stock","Stok","stock", df=df)
    # Açık sipariş muhtemel adları:
    open_col     = _pick(".SipÇA", df=df)
    reorder_col  = _pick(".ReOrder","ReOrder","reorder","Min Stok","erp_reorder", df=df)
    safety_col   = _pick(".Safety","Safety","safety","Güvenlik Stok","Guvenlik Stok","erp_safety", df=df)
    color_col    = _pick("Color.1","Color","Renk","color", df=df)
    width_col    = _pick("Width","Genişlik","Genislik","width_mm","Width_mm", df=df)
    unit_col     = _pick("Birim","Unit","unit", df=df)
    abc_col      = _pick("ABC","abc_class","ABC_Class", df=df)

    out = pd.DataFrame(index=df.index)
    out["material_id"]      = df[item_col] if item_col else None
    out["material_variant"] = df[name_col] if name_col else None
    out["supplier"]         = df[supplier_col] if supplier_col else None
    out["lead_time_days"]   = df[lt_col] if lt_col else None

    out["stock"]        = df[stock_col].apply(_to_float) if stock_col else None
    out["open_orders"]  = df[open_col].apply(_to_float) if open_col else 0.0
    # toplam = depo + açık sipariş
    out["total"]        = (out["stock"].fillna(0) + pd.Series(out["open_orders"]).fillna(0))

    out["erp_reorder"]  = df[reorder_col].apply(_to_float) if reorder_col else None
    out["erp_safety"]   = df[safety_col].apply(_to_float) if safety_col else None

    out["color"]        = df[color_col] if color_col else None
    out["width_mm"]     = df[width_col].apply(_to_float) if width_col else None
    out["unit"]         = df[unit_col] if unit_col else None
    out["abc_class"]    = df[abc_col] if abc_col else None

        
    def _flag(total, reorder, safety):
        try:
            if safety is not None and float(total) < float(safety):
                return "red"
            if reorder is not None and float(total) < float(reorder):
                return "yellow"
            return "info"
        except:
            return "info"



    out['final_flag'] = [_flag(total, reorder, safety) for total, reorder, safety in 
                         zip(out["total"], out["erp_reorder"], out["erp_safety"])]
    return out
