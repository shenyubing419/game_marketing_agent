from __future__ import annotations

import pandas as pd
import plotly.express as px


def create_bar_chart(df: pd.DataFrame, x: str, y: str, title: str):
    """Create a simple bar chart for ranked business metrics."""
    return px.bar(df, x=x, y=y, title=title, text_auto=".2s")


def create_scatter_chart(df: pd.DataFrame, x: str, y: str, color: str, title: str):
    """Create a scatter chart for relationship and efficiency diagnostics."""
    hover_fields = [column for column in ["creator_id", "platform", "content_type"] if column in df.columns]
    return px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        hover_data=hover_fields,
        title=title,
    )


def create_top_creators_chart(creator_metrics: pd.DataFrame, metric: str):
    """Visualize the strongest creators by conversions or views."""
    if metric not in {"conversions", "views"}:
        raise ValueError(f"不支持的达人柱状图指标：`{metric}`")

    title = "Top 达人转化量" if metric == "conversions" else "Top 达人曝光量"
    ranked = creator_metrics.sort_values(metric, ascending=False).head(20)
    return px.bar(
        ranked,
        x="creator_id",
        y=metric,
        color=metric,
        title=title,
        text_auto=".2s",
    )


def create_engagement_distribution_chart(creator_metrics: pd.DataFrame):
    """Show how engagement rates are distributed across creators."""
    return px.histogram(
        creator_metrics,
        x="engagement_rate",
        nbins=20,
        title="达人互动率分布",
    )


def create_cost_conversion_chart(creator_metrics: pd.DataFrame):
    """Reveal the relationship between spend and conversion output by creator."""
    return px.scatter(
        creator_metrics,
        x="cost",
        y="conversions",
        color="engagement_rate",
        hover_data=["creator_id", "views", "clicks", "cpa"],
        title="达人花费与转化关系",
    )
