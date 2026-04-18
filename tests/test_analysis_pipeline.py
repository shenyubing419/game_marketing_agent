import pandas as pd

from src.analysis import (
    build_agent_summary,
    build_platform_summary,
    coerce_numeric_columns,
    compute_kpis,
    normalize_dimension_columns,
)
from src.charts import create_cost_conversion_chart, create_engagement_distribution_chart, create_top_creators_chart
from src.filters import apply_filters, summarize_filter_state
from src.metrics import build_creator_metrics
from src.reporting import build_review_cards, build_text_report
from src.validators import REQUIRED_COLUMNS, validate_required_columns


def load_sample_df() -> pd.DataFrame:
    df = pd.read_csv("data/sample_data.csv")
    df = coerce_numeric_columns(df)
    return compute_kpis(df)


def test_required_columns_are_present() -> None:
    df = pd.read_csv("data/sample_data.csv")
    validation = validate_required_columns(df, REQUIRED_COLUMNS)
    assert validation["is_valid"] is True
    assert validation["missing_columns"] == []


def test_filtering_changes_row_count() -> None:
    df = load_sample_df()
    filtered_df = apply_filters(df, {"platform": ["Douyin"], "content_type": ["short_video"], "creator_id": []})
    summary = summarize_filter_state(df, filtered_df, {"platform": ["Douyin"], "content_type": ["short_video"], "creator_id": []})
    assert summary["raw_rows"] == 10
    assert summary["filtered_rows"] == 2


def test_kpis_and_grouped_outputs() -> None:
    df = load_sample_df()
    summary = build_agent_summary(df)
    platform_summary = build_platform_summary(df)
    creator_metrics = build_creator_metrics(df)
    assert summary["total_conversions"] > 0
    assert not platform_summary.empty
    assert not creator_metrics.empty


def test_reporting_outputs() -> None:
    df = load_sample_df()
    summary = build_agent_summary(df)
    platform_summary = build_platform_summary(df)
    creator_metrics = build_creator_metrics(df)
    cards = build_review_cards(
        creator_metrics=creator_metrics,
        platform_summary=platform_summary,
        agent_summary=summary,
    )
    report = build_text_report(
        filter_summary={"active_filters": {}, "raw_rows": 10, "filtered_rows": 10},
        agent_summary=summary,
        rule_summary=["测试结论"],
        creator_metrics=creator_metrics,
        platform_summary=platform_summary,
    )
    assert len(cards) >= 1
    assert "投放复盘报告" in report


def test_zero_division_and_missing_dimensions_are_handled() -> None:
    df = pd.DataFrame(
        [
            {
                "creator_id": "",
                "platform": None,
                "content_type": "  ",
                "views": 0,
                "likes": 10,
                "comments": 2,
                "shares": 1,
                "clicks": 0,
                "conversions": 0,
                "follows_gained": 0,
                "cost": 50,
            }
        ]
    )

    df = normalize_dimension_columns(coerce_numeric_columns(df))
    df = compute_kpis(df)

    assert df.loc[0, "creator_id"] == "未填写达人"
    assert df.loc[0, "platform"] == "未填写平台"
    assert df.loc[0, "content_type"] == "未填写内容类型"
    assert df.loc[0, "engagement_rate"] == 0
    assert df.loc[0, "conversion_rate"] == 0
    assert df.loc[0, "follow_cost"] == 0
    assert df.loc[0, "cpa"] == 0


def test_chart_builders_return_placeholder_figures_for_empty_data() -> None:
    creator_metrics = pd.DataFrame(
        columns=[
            "creator_id",
            "views",
            "likes",
            "comments",
            "shares",
            "clicks",
            "conversions",
            "follows_gained",
            "cost",
            "engagement_rate",
            "conversion_rate",
            "follow_cost",
            "cpa",
        ]
    )

    top_fig = create_top_creators_chart(creator_metrics, metric="conversions")
    distribution_fig = create_engagement_distribution_chart(creator_metrics)
    scatter_fig = create_cost_conversion_chart(creator_metrics)

    assert top_fig.layout.annotations[0].text == "当前达人数据为空，暂时无法生成排行图。"
    assert distribution_fig.layout.annotations[0].text == "当前达人数据为空，暂时无法生成分布图。"
    assert scatter_fig.layout.annotations[0].text == "当前达人数据为空，暂时无法生成散点图。"
