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

DIMENSION_COLUMNS = ["creator_id", "platform", "content_type"]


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


def summarize_required_field_issues(df: pd.DataFrame, required_columns: Iterable[str]) -> pd.DataFrame:
    """Summarize null/blank counts for required fields so the UI can explain degraded data quality."""
    issues: list[dict[str, int]] = []
    for column in required_columns:
        if column not in df.columns:
            continue

        null_count = int(df[column].isna().sum())
        blank_count = 0
        if df[column].dtype == "object":
            blank_count = int(df[column].astype(str).str.strip().eq("").sum())

        issues.append(
            {
                "column": column,
                "null_count": null_count,
                "blank_count": blank_count,
                "issue_count": null_count + blank_count,
            }
        )

    return pd.DataFrame(issues).sort_values(["issue_count", "column"], ascending=[False, True]).reset_index(drop=True)
