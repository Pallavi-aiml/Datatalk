"""
context_builder.py — Builds the LLM Context String

Converts the raw schema profile into a structured plain-text
context that the LLM can understand. This is injected into
every prompt so the model knows exactly what columns exist,
their types, and what the data looks like.

Think of this as the "document" in a RAG pipeline — we're
giving the LLM the knowledge it needs to write correct Pandas.
"""

import pandas as pd


def build_context(df: pd.DataFrame, schema: list[dict]) -> str:
    """
    Convert a DataFrame + its profile into a rich context string.

    The context includes:
      1. Dataset shape
      2. Column details (name, dtype, nulls, sample values, stats)
      3. First 3 rows as a formatted table
    """
    lines = []

    lines.append("You are a data analyst. Here is the dataset:\n")
    lines.append(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns\n")

    lines.append("Columns:")
    for col in schema:
        # Base info
        null_note = f"  [{col['nulls']} nulls]" if col["nulls"] > 0 else ""
        line = f"  - {col['name']!r} ({col['dtype']}){null_note}"
        line += f":  sample = {col['sample']}"

        # Append stats for numeric columns
        if col["stats"]:
            s = col["stats"]
            line += f"  |  min={s['min']}, max={s['max']}, mean={s['mean']}"

        lines.append(line)

    lines.append("")
    lines.append("First 3 rows:")
    lines.append(df.head(3).to_string(index=False))
    lines.append("")

    return "\n".join(lines)
