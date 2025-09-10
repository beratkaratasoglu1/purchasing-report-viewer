# Purchasing Report Viewer (Presentation-Only)

This app presents ERP purchasing data using canonical mappings from **data/materials.csv** and **data/colors.csv**.
No substitution/coverage logic is used. It shows both **ReOrder** and **Safety** thresholds with red/yellow flags,
provides a unified **Search (Category→Material→Variants)** view, **Critical** boards/lists, and a **Catalog** page
that opens for a selected variant and shows:
- A) Same `material_id` + same `color`
- B) Same canonical `material` + same `color`

## Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```

On the main page:
1) The app auto-loads **data/materials.csv** and **data/colors.csv** (you can replace these with your real files).
2) Upload an ERP Excel file (.xlsx).

## Files
- `app.py` — main entry; auto-loads /data CSVs and lets you optionally override for current session.
- `apa/ingest.py` — reads ERP, outputs: material_id, material_variant, stock, erp_reorder, erp_safety, color, flags, etc.
- `apa/materials.py` — loads materials from /data and attaches canonical `material` and `category` to ERP rows.
- `apa/colors.py` — loads colors from /data (used for search/filter convenience; ERP color text is not modified).
- `apa/issues.py` — visibility-only data checks (missing in materials.csv, missing thresholds, negative stock).
- `pages/` — Search Tree, Critical Board, Critical List, Catalog, Drilldown (safe with missing columns).

## Notes
- Special characters are preserved (UTF-8/UTF-8-SIG).
- No operational actions; purely presentation.
- You can still upload alternate materials/colors in-session to test changes (does not modify /data).

