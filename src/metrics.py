from __future__ import annotations

import pandas as pd

AGGREGATION_COLUMNS = [
    "views",
    "likes",
    "comments",
    "shares",
    "clicks",
    "conversions",
    "follows_gained",
    "cost",
]

SUPPORTED_GROUP_FIELDS = {"creator_id", "platform", "content_type"}


def safe_divide(numerator: pd.Series | float, denominator: pd.Series | float) -> pd.Series | float:
    """Prevent division-by-zero from producing inf values in KPI columns."""
    if isinstance(denominator, pd.Series):
        denominator = denominator.replace(0, pd.NA)
    elif denominator == 0:
        return 0.0

    result = numerator / denominator
    if isinstance(result, pd.Series):
        return result.fillna(0)
    return float(result) if pd.notna(result) else 0.0


def add_ratio_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Append core business KPIs on top of an aggregated dataframe."""
    interactions = df["likes"] + df["comments"] + df["shares"]
    df["engagement_rate"] = safe_divide(interactions, df["views"])
    df["conversion_rate"] = safe_divide(df["conversions"], df["clicks"])
    df["follow_cost"] = safe_divide(df["cost"], df["follows_gained"])
    df["cpa"] = safe_divide(df["cost"], df["conversions"])
    return df


def build_creator_metrics(df: pd.DataFrame, sort_by: str = "conversions", top_n: int = 20) -> pd.DataFrame:
    """Aggregate creator-level totals, compute KPIs, and return a ranked dataframe."""
    return build_dimension_metrics(df, group_field="creator_id", sort_by=sort_by, top_n=top_n)


def build_dimension_metrics(
    df: pd.DataFrame,
    group_field: str,
    sort_by: str = "conversions",
    top_n: int = 20,
) -> pd.DataFrame:
    """Aggregate metrics by a supported business dimension and return a ranked dataframe."""
    if group_field not in SUPPORTED_GROUP_FIELDS:
        raise ValueError(f"不支持的聚合维度：`{group_field}`")
    if group_field not in df.columns:
        raise ValueError(f"缺少 `{group_field}` 字段，无法生成聚合结果。")

    missing_metric_columns = [column for column in AGGREGATION_COLUMNS if column not in df.columns]
    if missing_metric_columns:
        missing_text = ", ".join(missing_metric_columns)
        raise ValueError(f"缺少聚合所需字段：{missing_text}")

    grouped_metrics = (
        df.groupby(group_field, dropna=False)[AGGREGATION_COLUMNS]
        .sum()
        .reset_index()
    )
    grouped_metrics = add_ratio_metrics(grouped_metrics)

    if sort_by not in grouped_metrics.columns:
        raise ValueError(f"不支持的排序字段：`{sort_by}`")

    return grouped_metrics.sort_values(sort_by, ascending=False).head(top_n).reset_index(drop=True)
