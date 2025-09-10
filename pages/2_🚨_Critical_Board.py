import streamlit as st
import pandas as pd

st.title("Critical Board — (total vs thresholds)")

df = st.session_state.get("df")
if df is None:
    st.info("Load files on the main page first.")
    st.stop()

is_red = (df.get("final_flag") == "red")
is_yel = (df.get("final_flag") == "yellow")

c1, c2, c3 = st.columns(3)
c1.metric("RED", int(is_red.sum()))
c2.metric("YELLOW", int(is_yel.sum()))
c3.metric("TOTAL", len(df))

view = df[is_red | is_yel].copy()
for cat, g1 in view.groupby("category") if "category" in view.columns else [("All", view)]:
    st.subheader(f"{cat}")
    cols = ["material_id","material","material_variant","color","width_mm",
            "stock","open_orders","total",
            "erp_reorder", "erp_safety",
            "final_flag","supplier","lead_time_days"]
    cols = [c for c in cols if c in g1.columns]
    st.dataframe(g1[cols], use_container_width=True)

