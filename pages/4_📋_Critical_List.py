import streamlit as st
import pandas as pd
import numpy as np

st.title("Critical List — Prioritized (total vs thresholds)")

df = st.session_state.get("df")
if df is None:
    st.info("Load files on the main page first.")
    st.stop()

include_yellow = st.checkbox("Include Yellow", value=False)

is_red = (df.get("final_flag") == "red")
is_yel = (df.get("final_flag") == "yellow")
mask = is_red | (is_yel if include_yellow else False)

f = df[mask].copy()

def gap(row):
    # en sert eşik (safety) ile fark önceliklendiriliyor
    try:
        safety = float(row.get("erp_safety") or np.nan)
        reorder = float(row.get("erp_reorder") or np.nan)
        total = float(row.get("total") or 0.0)
    except:
        safety = np.nan; reorder = np.nan; total = 0.0
    target = safety if pd.notna(safety) else reorder
    if pd.isna(target):
        return 0.0
    return target - total  # pozitif: eksik miktar

f["priority_gap"] = f.apply(gap, axis=1)
f = f.sort_values(["final_flag","priority_gap"], ascending=[True, False])

cols = ["material_id","material","material_variant","category","color","width_mm",
        "stock","open_orders","total",
        "erp_reorder", "erp_safety",
        "final_flag","supplier","lead_time_days","priority_gap"]
cols = [c for c in cols if c in f.columns]
st.dataframe(f[cols], use_container_width=True)
