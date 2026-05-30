"""
utils.py — Chart Rendering + Download Helpers

Provides:
  auto_chart()       — detects if result warrants a chart, renders it
  download_button()  — Streamlit CSV download for any DataFrame result
  summarise_df()     — generates a natural-language summary of the dataset
"""

from __future__ import annotations
import pandas as pd
import streamlit as st


# ── Auto chart ─────────────────────────────────────────────────────────────────

def auto_chart(result, question: str = "") -> None:
    """
    If `result` is a DataFrame or Series with numeric data,
    attempt to render an appropriate Streamlit chart.

    Logic:
      - Series or 1-col DataFrame → bar chart
      - 2-col DataFrame (cat + num) → bar chart
      - 2-col DataFrame (num + num) → scatter chart
      - "trend/time/month/date" in question → line chart
    """
    q = question.lower()

    # Normalise Series to DataFrame
    if isinstance(result, pd.Series):
        df = result.reset_index()
        df.columns = [str(c) for c in df.columns]
    elif isinstance(result, pd.DataFrame):
        df = result.copy()
    else:
        return  # scalar / list — nothing to chart

    if df.empty or len(df) < 2:
        return

    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    cat_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]

    if not num_cols:
        return

    st.caption("📊 Auto-chart")

    # Time-series hint → line chart
    time_keywords = ("trend", "over time", "monthly", "daily", "weekly", "yearly",
                     "date", "year", "month", "week", "day", "time")
    is_time = any(k in q for k in time_keywords)

    try:
        if cat_cols and num_cols:
            plot_df = df.set_index(cat_cols[0])[[num_cols[0]]]
            if is_time:
                st.line_chart(plot_df)
            else:
                st.bar_chart(plot_df)

        elif len(num_cols) >= 2 and ("vs" in q or "corr" in q or "scatter" in q):
            st.scatter_chart(
                df[[num_cols[0], num_cols[1]]]
                .rename(columns={num_cols[0]: "x", num_cols[1]: "y"})
            )

        elif num_cols:
            # Single numeric column — bar over index
            if is_time:
                st.line_chart(df[num_cols[0]])
            else:
                st.bar_chart(df[num_cols[0]])

    except Exception:
        pass  # charts are enhancement-only; never crash the app


# ── Download button ────────────────────────────────────────────────────────────

def download_button(result, filename: str = "result.csv") -> None:
    """
    Render a Streamlit download button for DataFrame/Series results.
    Silently skips if result is a scalar.
    """
    if isinstance(result, pd.Series):
        df = result.reset_index()
    elif isinstance(result, pd.DataFrame):
        df = result
    else:
        return

    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download result as CSV",
        data=csv_bytes,
        file_name=filename,
        mime="text/csv",
    )


# ── Natural language dataset summary ──────────────────────────────────────────

def summarise_df(df: pd.DataFrame) -> str:
    """
    Build a short natural-language summary of the uploaded dataset.
    Used on first load so the user knows what they're working with.
    """
    num_cols = df.select_dtypes("number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()

    lines = [
        f"**{len(df):,} rows × {len(df.columns)} columns**",
        "",
    ]

    if num_cols:
        lines.append(f"**Numeric columns ({len(num_cols)}):** {', '.join(f'`{c}`' for c in num_cols[:8])}"
                     + (" …" if len(num_cols) > 8 else ""))

    if cat_cols:
        lines.append(f"**Text/category columns ({len(cat_cols)}):** {', '.join(f'`{c}`' for c in cat_cols[:8])}"
                     + (" …" if len(cat_cols) > 8 else ""))

    total_nulls = int(df.isnull().sum().sum())
    if total_nulls:
        lines.append(f"⚠️ **{total_nulls:,} missing values** across the dataset")
    else:
        lines.append("✅ No missing values")

    return "\n".join(lines)
