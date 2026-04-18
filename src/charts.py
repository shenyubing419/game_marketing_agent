from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _build_empty_figure(title: str, message: str):
    """Return a lightweight placeholder chart when the current dataset cannot support visualization."""
    figure = go.Figure()
    figure.update_layout(title=title)
    figure.add_annotation(text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False)
    return figure


def _has_required_columns(df: pd.DataFrame, required_columns: list[str]) -> bool:
    """Check that the chart dataframe contains the fields needed by the target visualization."""
    return all(column in df.columns for column in required_columns)


def create_bar_chart(df: pd.DataFrame, x: str, y: str, title: str):
    """Create a simple bar chart for ranked business metrics."""
    if df.empty or not _has_required_columns(df, [x, y]):
        return _build_empty_figure(title, "当前数据不足，暂时无法生成图表。")
    return px.bar(df, x=x, y=y, title=title, text_auto=".2s")


def create_scatter_chart(df: pd.DataFrame, x: str, y: str, color: str, title: str):
    """Create a scatter chart for relationship and efficiency diagnostics."""
    if df.empty or not _has_required_columns(df, [x, y, color]):
        return _build_empty_figure(title, "当前数据不足，暂时无法生成图表。")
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
    if creator_metrics.empty or not _has_required_columns(creator_metrics, ["creator_id", metric]):
        return _build_empty_figure(title, "当前达人数据为空，暂时无法生成排行图。")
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
    if creator_metrics.empty or not _has_required_columns(creator_metrics, ["engagement_rate"]):
        return _build_empty_figure("达人互动率分布", "当前达人数据为空，暂时无法生成分布图。")
    return px.histogram(
        creator_metrics,
        x="engagement_rate",
        nbins=20,
        title="达人互动率分布",
    )


def create_cost_conversion_chart(creator_metrics: pd.DataFrame):
    """Reveal the relationship between spend and conversion output by creator."""
    required_columns = ["cost", "conversions", "engagement_rate", "creator_id", "views", "clicks", "cpa"]
    if creator_metrics.empty or not _has_required_columns(creator_metrics, required_columns):
        return _build_empty_figure("达人花费与转化关系", "当前达人数据为空，暂时无法生成散点图。")
    return px.scatter(
        creator_metrics,
        x="cost",
        y="conversions",
        color="engagement_rate",
        hover_data=["creator_id", "views", "clicks", "cpa"],
        title="达人花费与转化关系",
    )
