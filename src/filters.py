from __future__ import annotations

import pandas as pd


FILTER_FIELDS = ["platform", "content_type", "creator_id"]


def build_filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    """Build sorted sidebar filter options from the uploaded dataset."""
    options: dict[str, list[str]] = {}
    for field in FILTER_FIELDS:
        if field in df.columns:
            values = df[field].dropna().astype(str).sort_values().unique().tolist()
            options[field] = values
        else:
            options[field] = []
    return options


def apply_filters(df: pd.DataFrame, selected_filters: dict[str, list[str]]) -> pd.DataFrame:
    """Apply multi-select filters and return the filtered dataframe."""
    filtered_df = df.copy()
    for field, selected_values in selected_filters.items():
        if field in filtered_df.columns and selected_values:
            filtered_df = filtered_df[filtered_df[field].astype(str).isin(selected_values)]
    return filtered_df


def summarize_filter_state(raw_df: pd.DataFrame, filtered_df: pd.DataFrame, selected_filters: dict[str, list[str]]) -> dict:
    """Summarize current filter selections and row impact for UI display."""
    active_filters = {
        field: values for field, values in selected_filters.items() if values
    }
    return {
        "active_filters": active_filters,
        "raw_rows": int(raw_df.shape[0]),
        "filtered_rows": int(filtered_df.shape[0]),
    }
