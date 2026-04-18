import pandas as pd

from src.analysis import build_agent_summary, build_platform_summary, coerce_numeric_columns, compute_kpis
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
