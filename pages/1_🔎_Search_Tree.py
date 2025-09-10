# pages/1_🔎_Search_Tree.py
import streamlit as st
import pandas as pd
from bisect import bisect_left, bisect_right
import numpy as np
import pandas as pd
import streamlit as st

def _to_num(s):
    return pd.to_numeric(s, errors="coerce")

def summarize_group(g: pd.DataFrame, agg_mode: str = "sum") -> dict:
    """
    agg_mode: 'sum' (varsayılan) → varyantların güvenlik ve reorder eşiklerini toplar.
              'max' → daha esnek/substitutable ürünler için maksimumu alır.
    """
    # Kolon adları ingest.py ile aynı
    total_col   = "total"
    safety_col  = "erp_safety"
    reorder_col = "erp_reorder"
    lt_col      = "lead_time_days"

    # sayısala çevir
    tot   = _to_num(g[total_col]).fillna(0).sum()
    safes = _to_num(g[safety_col]).fillna(0)
    reord = _to_num(g[reorder_col]).fillna(0)
    lt    = _to_num(g[lt_col]).dropna().mean() if lt_col in g.columns else np.nan

    if agg_mode == "max":
        safe_agg = safes.max() if len(safes) else 0.0
        reor_agg = reord.max() if len(reord) else 0.0
    else:  # 'sum'
        safe_agg = safes.sum()
        reor_agg = reord.sum()

    # kritiklik (toplam stoğu grup eşiği ile kıyasla)
    if tot <= max(0.0, safe_agg):
        status, icon = "CRITICAL (≤ Safety)", "🔴"
    elif tot <= max(0.0, reor_agg):
        status, icon = "WARNING (≤ ReOrder)", "🟡"
    else:
        status, icon = "OK (> ReOrder)", "🟢"

    return {
        "total": float(tot),
        "agg_safety": float(safe_agg),
        "agg_reorder": float(reor_agg),
        "lead_time": float(lt) if not np.isnan(lt) else None,
        "status": status,
        "icon": icon,
        "variant_count": int(len(g)),
    }

def render_summary_card(title: str, s: dict, mode_note: str):
    st.markdown(f"##### {title}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total (Stock+Open)", f"{s['total']:.0f}")
    c2.metric("Agg. Safety", f"{s['agg_safety']:.0f}")
    c3.metric("Agg. ReOrder", f"{s['agg_reorder']:.0f}")
    c4.metric("Lead Time (d)", "—" if s['lead_time'] is None else f"{s['lead_time']:.0f}")
    st.caption(f"Variants in group: {s['variant_count']}  •  Threshold mode: {mode_note}")
    st.markdown(f"{s['icon']} **{s['status']}**")
    st.markdown("---")


st.title("Search — Category → Material → Variants")

# ---------- DATA ----------
df = st.session_state.get("df")
if df is None:
    st.info("Load files on the main page first.")
    st.stop()

# Build/fetch indexes (safe fallback if app.py didn't build them)
idx = st.session_state.get("indexes", {})
if not idx:
    by_id = df.groupby("material_id", dropna=False).indices if "material_id" in df.columns else {}
    ids_sorted = sorted(df["material_id"].dropna().astype(str).unique().tolist()) if "material_id" in df.columns else []
    lower = {}
    for col in ("material_id", "material", "material_variant", "category", "supplier", "color"):
        if col in df.columns:
            lower[col] = df[col].astype(str).str.lower()
    st.session_state.indexes = {"by_id": by_id, "ids_sorted": ids_sorted, "lower": lower}
idx = st.session_state.indexes
by_id = idx.get("by_id", {})
ids_sorted = idx.get("ids_sorted", [])
lower = idx.get("lower", {})

# ---------- VIEW ROUTER (inline catalog; no page navigation) ----------
view = st.session_state.get("search_view", "search")   # "search" | "catalog"
catalog_key = st.session_state.get("catalog_key")      # {"material_id":..., "color":...}

def render_catalog_inline(df: pd.DataFrame, key: dict):
    st.subheader("Catalog — Neighborhood View (inline)")
    mid = key.get("material_id")
    clr = key.get("color")
    st.caption(f"Focus: material_id = `{mid}`, color = `{clr}`")

    cols_base = [
        "material_id","material","material_variant","category","color","width_mm",
        "stock","open_orders","total",
        "erp_reorder","flag_reorder","erp_safety","flag_safety","final_flag",
        "supplier","lead_time_days"
    ]
    pick = lambda d: [c for c in cols_base if c in d.columns]

    # ===== A) SAME material_id + SAME color ========================================
    st.markdown("**A) Same material_id + same color**")
    a = df[(df["material_id"] == mid) & (df["color"] == clr)]
    st.dataframe(a, use_container_width=True)

    if not a.empty:
        # Toplama modu: 'sum' daha muhafazakâr, istersen 'max' deneyebilirsin.
        a_sum = summarize_group(a, agg_mode="sum")
        render_summary_card("A Totals & Criticality", a_sum, mode_note="sum")
    else:
        st.info("No rows for this material_id + color.")

    # ===== B) SAME canonical material + SAME color (varsa) =========================
    st.markdown("**B) Same canonical material + same color**")
    if "material" in df.columns:
        mats = a["material"].dropna().unique().tolist()
        if mats:
            b = df[(df["material"].isin(mats)) & (df["color"] == clr)]
            st.caption(f"Material(s): {', '.join(mats)}")
            st.dataframe(b, use_container_width=True)

            if not b.empty:
                b_sum = summarize_group(b, agg_mode="sum")
                render_summary_card("B Totals & Criticality", b_sum, mode_note="sum")
        else:
            st.info("No canonical material found for this selection.")
    else:
        st.caption("Canonical material column not present; skipping section B.")

    # Geri
    if st.button("← Back to Search", type="secondary"):
        st.session_state.search_view = "search"
        st.session_state.catalog_key = None
        st.rerun()

# If user is in catalog subview, render and exit early.
if view == "catalog" and isinstance(catalog_key, dict):
    render_catalog_inline(df, catalog_key)
    st.stop()

# ---------- SEARCH CONTROLS (no form; no st.stop) ----------
scope = st.radio("Search scope", ["Material ID", "All fields"], horizontal=True, index=0, key="scope_radio")
q = st.text_input("Search", placeholder="e.g. 30005010 or V60-6C ...", key="q_input")

# Facets
cats = sorted(df["category"].dropna().unique().tolist()) if "category" in df.columns else []
sups = sorted(df["supplier"].dropna().unique().tolist()) if "supplier" in df.columns else []
clrs = sorted(df["color"].dropna().unique().tolist()) if "color" in df.columns else []
flag_opts = ["red","yellow","info"]

sel_cat = st.multiselect("Category", cats, key="facet_cat")
sel_sup = st.multiselect("Supplier", sups, key="facet_sup")
sel_clr = st.multiselect("Color", clrs, key="facet_clr")
sel_final = st.multiselect("Final flag", flag_opts, default=[], key="facet_flag")

# We compute results only when user presses this button.
if st.button("Search", type="primary", use_container_width=False, key="btn_run"):
    st.session_state["__last_query"] = {
        "scope": scope, "q": q, "sel_cat": sel_cat, "sel_sup": sel_sup, "sel_clr": sel_clr, "sel_final": sel_final
    }

# Pull last query; if none yet, show hint and exit.
last = st.session_state.get("__last_query")
if not last:
    st.caption("Enter criteria and click **Search**.")
    st.stop()

# ---------- EXECUTE SEARCH USING LAST QUERY (so buttons can work on rerun) ----------
scope = last["scope"]; q = last["q"]
sel_cat = last["sel_cat"]; sel_sup = last["sel_sup"]; sel_clr = last["sel_clr"]; sel_final = last["sel_final"]

f = df

# Fast path: Material ID
if scope == "Material ID" and q and q.strip():
    key = q.strip()
    if key in by_id:
        f = df.iloc[by_id[key]]
    else:
        lo = bisect_left(ids_sorted, key)
        hi = bisect_right(ids_sorted, key + "\uffff")
        cand = set(ids_sorted[lo:hi])
        f = df[df["material_id"].isin(cand)] if cand else df.iloc[0:0]

# Full-text path
elif scope == "All fields" and q and q.strip():
    toks = q.lower().split()
    masks = []
    for col in ("material_id", "material", "material_variant", "category", "supplier", "color"):
        s = lower.get(col)
        if s is not None:
            masks.append(s.apply(lambda x: all(t in x for t in toks)))
    if masks:
        m = masks[0]
        for mm in masks[1:]:
            m = m | mm
        f = df[m]

# Facets
if sel_cat:   f = f[f["category"].isin(sel_cat)]
if sel_sup:   f = f[f["supplier"].isin(sel_sup)]
if sel_clr:   f = f[f["color"].isin(sel_clr)]
if sel_final: f = f[f["final_flag"].isin(sel_final)]

# Render cap
MAX_ROWS = 2000
if len(f) > MAX_ROWS:
    st.warning(f"Showing first {MAX_ROWS} rows of {len(f)}; refine your search.")
    f = f.head(MAX_ROWS)

# ---------- RESULTS ----------
if f.empty:
    st.info("No results.")
    st.stop()

grouped = f.groupby("category") if "category" in f.columns else [("All", f)]
row_id = 0
for cat, g1 in grouped:
    st.markdown(f"### {cat}")
    group_col = "material" if "material" in g1.columns else "material_id"
    for mat, g2 in g1.groupby(group_col):
        st.markdown(f"- **{mat}**")
        with st.expander(f"Show variants ({len(g2)})", expanded=False):
            for _, r in g2.reset_index(drop=True).iterrows():
                row_id += 1
                st.write(f"- {r.get('material_id')} — {r.get('material_variant')} — (total={r.get('total')})")

                # One real button per row, unique key:
                if st.button("Open Catalog", key=f"catalog_btn_{row_id}"):
                    st.session_state.catalog_key = {"material_id": r.get("material_id"), "color": r.get("color")}
                    st.session_state.search_view = "catalog"
                    st.rerun()
