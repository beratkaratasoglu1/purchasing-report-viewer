# app.py
import streamlit as st
import pandas as pd
import io
from apa.ingest import read_erp_excel
from apa.materials import attach_materials  # we'll pass a df for materials
from apa.colors import load_colors_from_path  # optional, only if you use colors
from apa.issues import detect_issues
from apa.indexes import build_indexes

st.set_page_config(page_title="Purchasing Report Viewer", layout="wide")
st.title("Purchasing Report Viewer")

# =============== Uploads (runtime only) ==================
st.subheader("1) Upload master materials & ERP report")

colA, colB = st.columns(2)
with colA:
    up_mats = st.file_uploader("Upload materials.csv (required)", type=["csv"], key="mats_csv")
with colB:
    erp_file = st.file_uploader("Upload ERP Excel (.xlsx, required)", type=["xlsx"], key="erp_xlsx")

# Optional colors (only if your app uses them elsewhere)
with st.expander("Optional: Upload colors.csv (only if used)"):
    up_cols = st.file_uploader("Upload colors.csv (optional)", type=["csv"], key="cols_csv")

# =============== Cached readers ==========================
@st.cache_data(show_spinner=False)
def _read_materials_csv(file_bytes: bytes) -> pd.DataFrame:
    # robust CSV read
    bio = io.BytesIO(file_bytes)
    try:
        df = pd.read_csv(bio, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    except Exception:
        bio.seek(0)
        df = pd.read_csv(bio, dtype=str, encoding="latin1", keep_default_na=False)
    return df

@st.cache_data(show_spinner=False, ttl=60*30)  # cache for the session
def _read_erp_excel(file_bytes: bytes) -> pd.DataFrame:
    return read_erp_excel(io.BytesIO(file_bytes))

@st.cache_data(show_spinner=False)
def _read_colors_csv(file_bytes: bytes) -> pd.DataFrame:
    bio = io.BytesIO(file_bytes)
    try:
        df = pd.read_csv(bio, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    except Exception:
        bio.seek(0)
        df = pd.read_csv(bio, dtype=str, encoding="latin1", keep_default_na=False)
    return df

# =============== Gatekeeping & parsing ===================
if up_mats is None or erp_file is None:
    st.info("Please upload **materials.csv** and **ERP Excel (.xlsx)** to begin.")
    st.stop()

try:
    mats = _read_materials_csv(up_mats.getvalue())
    df = _read_erp_excel(erp_file.getvalue())

    # Optional colors
    cols = _read_colors_csv(up_cols.getvalue()) if up_cols else pd.DataFrame()

    # Attach canonical materials (expects materials df)
    df = attach_materials(df, mats)

    # Optional: pyarrow backend for faster string ops
    try:
        df = df.convert_dtypes(dtype_backend="pyarrow")
    except Exception:
        pass

    st.session_state.materials = mats
    st.session_state.colors = cols
    st.session_state.df = df

    # Build indexes / detect issues once
    if "indexes" not in st.session_state:
        st.session_state.indexes = build_indexes(df)
        st.session_state.issues = detect_issues(df, mats)

    with st.expander("Detected columns", expanded=False):
        st.write(sorted(list(df.columns)))

    st.success(f"Files loaded. Rows: {len(df):,} • Columns: {len(df.columns)}")
    st.dataframe(df.head(50), use_container_width=True)

    # Utilities
    c1, c2 = st.columns(2)
    if c1.button("Clear cached data", use_container_width=True):
        _read_materials_csv.clear()
        _read_erp_excel.clear()
        _read_colors_csv.clear()
        st.toast("Cache cleared.", icon="🧹")
    if c2.button("Reset session", use_container_width=True):
        for k in ["materials", "colors", "df", "indexes", "issues"]:
            st.session_state.pop(k, None)
        st.experimental_rerun()

except Exception as e:
    st.error(f"Failed to load files: {e}")
    st.stop()
