from __future__ import annotations

import pandas as pd

from src.metrics import add_ratio_metrics, safe_divide

NUMERIC_COLUMNS = [
    "views",
    "likes",
    "comments",
    "shares",
    "clicks",
    "conversions",
    "follows_gained",
    "cost",
]

DIMENSION_DEFAULTS = {
    "creator_id": "未填写达人",
    "platform": "未填写平台",
    "content_type": "未填写内容类型",
}


def coerce_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convert metric columns to numeric values and coerce invalid entries to zero."""
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)
    return df


def normalize_dimension_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Fill empty business dimensions with stable labels so filters, tables, and charts remain demo-safe."""
    for column, fallback in DIMENSION_DEFAULTS.items():
        if column not in df.columns:
            continue

        cleaned = df[column].astype("string").str.strip()
        df[column] = cleaned.mask(cleaned.eq(""), pd.NA).fillna(fallback)
    return df


def compute_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """Append core KPI columns to the given dataframe."""
    return add_ratio_metrics(df)


def build_agent_summary(df: pd.DataFrame, as_markdown: bool = False) -> dict:
    """Build overall campaign metrics and optionally attach a short narrative summary."""
    total_views = df["views"].sum()
    total_clicks = df["clicks"].sum()
    total_conversions = df["conversions"].sum()
    total_cost = df["cost"].sum()
    total_follows = df["follows_gained"].sum()
    total_interactions = (df["likes"] + df["comments"] + df["shares"]).sum()

    summary = {
        "total_views": float(total_views),
        "total_clicks": float(total_clicks),
        "total_conversions": float(total_conversions),
        "total_cost": float(total_cost),
        "engagement_rate": safe_divide(total_interactions, total_views),
        "conversion_rate": safe_divide(total_conversions, total_clicks),
        "follow_cost": safe_divide(total_cost, total_follows),
        "cpa": safe_divide(total_cost, total_conversions),
    }

    if as_markdown:
        platform_summary = build_platform_summary(df)
        if platform_summary.empty:
            summary["narrative"] = "- 当前数据为空，暂时无法生成平台对比与策略总结。"
        else:
            best_conversion = platform_summary.sort_values("conversion_rate", ascending=False).iloc[0]
            best_cpa = platform_summary.sort_values("cpa", ascending=True).iloc[0]
            summary["narrative"] = "\n".join(
                [
                    f"- 整体互动率为 `{summary['engagement_rate']:.2%}`，转化率为 `{summary['conversion_rate']:.2%}`，说明当前投放链路的内容吸引力与承接效率已可初步评估。",
                    f"- `{best_conversion['platform']}` 的转化率最高，为 `{best_conversion['conversion_rate']:.2%}`，适合优先放量测试高转化内容。",
                    f"- `{best_cpa['platform']}` 的 CPA 最低，为 `{best_cpa['cpa']:.2f}`，适合继续优化预算配置并扩投同类达人。",
                    "- 建议下一步按 `platform + content_type + creator_id` 细分，定位高互动低转化与低成本高转化的组合，进一步做达人分层与素材复盘。",
                ]
            )
    return summary


def build_platform_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate campaign performance by platform and compute the same KPI set."""
    grouped = (
        df.groupby("platform", dropna=False)[NUMERIC_COLUMNS]
        .sum()
        .reset_index()
        .sort_values("cost", ascending=False)
    )
    return compute_kpis(grouped)
