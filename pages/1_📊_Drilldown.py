import streamlit as st
import pandas as pd

st.title("Drilldown — Category / Flags")

df = st.session_state.get("df")
if df is None:
    st.info("Load files on the main page first.")
    st.stop()

cats = sorted(df["category"].dropna().unique().tolist()) if "category" in df.columns else []
sel_cats = st.multiselect("Category", cats, default=cats)

flag_opts = ["red","yellow","info"]
sel_flag = st.multiselect("Final flag", flag_opts, default=["red","yellow"])

f = df.copy()
if cats:
    f = f[f["category"].isin(sel_cats)]
if "final_flag" in f.columns:
    f = f[f["final_flag"].isin(sel_flag)]

wanted = [
    "material_id","material","material_variant","category","color","width_mm",
    "stock","erp_reorder","erp_safety", "open_order", "total",  "final_flag",
    "supplier","lead_time_days","unit","abc_class"
]
cols = [c for c in wanted if c in f.columns]
st.dataframe(f[cols], use_container_width=True)
