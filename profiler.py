"""
profiler.py — CSV Schema Extraction

Extracts column names, dtypes, null counts, sample values,
and basic stats (min/max/mean) for numeric columns.
This is the "retrieval" layer of the Mini-RAG pipeline.
"""

import pandas as pd


def profile_csv(df: pd.DataFrame) -> list[dict]:
    """
    Profile every column in the DataFrame.

    Returns a list of dicts, one per column:
      {
        name    : str       — column name
        dtype   : str       — pandas dtype string
        nulls   : int       — count of missing values
        sample  : list      — up to 5 non-null sample values
        stats   : dict|None — {min, max, mean} for numeric cols, else None
      }
    """
    schema = []

    for col in df.columns:
        series = df[col]

        # Basic stats only for numeric columns
        if pd.api.types.is_numeric_dtype(series):
            stats = {
                "min":  round(float(series.min()), 4) if not series.isna().all() else None,
                "max":  round(float(series.max()), 4) if not series.isna().all() else None,
                "mean": round(float(series.mean()), 4) if not series.isna().all() else None,
            }
        else:
            stats = None

        schema.append({
            "name":   col,
            "dtype":  str(series.dtype),
            "nulls":  int(series.isnull().sum()),
            "sample": series.dropna().head(5).tolist(),
            "stats":  stats,
        })

    return schema
