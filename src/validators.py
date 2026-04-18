from __future__ import annotations

from typing import Iterable

import pandas as pd


REQUIRED_COLUMNS = [
    "creator_id",
    "platform",
    "content_type",
    "views",
    "likes",
    "comments",
    "shares",
    "clicks",
    "conversions",
    "follows_gained",
    "cost",
]


def detect_missing_columns(df: pd.DataFrame, required_columns: Iterable[str]) -> list[str]:
    """Return missing required fields while preserving the declared business order."""
    return [column for column in required_columns if column not in df.columns]


def validate_required_columns(df: pd.DataFrame, required_columns: Iterable[str]) -> dict:
    """Build a lightweight validation payload for UI rendering and downstream use."""
    missing_columns = detect_missing_columns(df, required_columns)
    return {
        "is_valid": len(missing_columns) == 0,
        "missing_columns": missing_columns,
    }


def summarize_dataset(df: pd.DataFrame) -> dict:
    """Provide a compact profile for the uploaded dataset."""
    missing_values = (
        df.isna()
        .sum()
        .rename("missing_count")
        .reset_index()
        .rename(columns={"index": "column"})
        .sort_values(["missing_count", "column"], ascending=[False, True])
    )

    return {
        "row_count": int(df.shape[0]),
        "column_count": int(df.shape[1]),
        "columns": df.columns.tolist(),
        "missing_values": missing_values,
    }
