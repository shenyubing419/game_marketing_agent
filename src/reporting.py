from __future__ import annotations

from datetime import datetime

import pandas as pd


def build_review_cards(
    *,
    creator_metrics: pd.DataFrame,
    platform_summary: pd.DataFrame,
    agent_summary: dict,
) -> list[dict[str, str]]:
    """Build portfolio-style review cards for quick operator-facing recap."""
    cards: list[dict[str, str]] = []

    if not creator_metrics.empty:
        top_creator = creator_metrics.sort_values("conversions", ascending=False).iloc[0]
        cards.append(
            {
                "title": "核心扩量达人",
                "value": str(top_creator["creator_id"]),
                "description": (
                    f"当前转化量最高，累计转化 {top_creator['conversions']:.0f}，"
                    f"CPA {top_creator['cpa']:.2f}，适合继续承接主预算。"
                ),
            }
        )

        low_efficiency = creator_metrics.sort_values("cpa", ascending=False).iloc[0]
        cards.append(
            {
                "title": "优先复盘对象",
                "value": str(low_efficiency["creator_id"]),
                "description": (
                    f"当前 CPA {low_efficiency['cpa']:.2f}，投入产出效率偏弱，"
                    "建议优先复盘选题、人群匹配和承接链路。"
                ),
            }
        )

    if not platform_summary.empty:
        best_platform = platform_summary.sort_values("conversion_rate", ascending=False).iloc[0]
        cards.append(
            {
                "title": "高转化平台",
                "value": str(best_platform["platform"]),
                "description": (
                    f"转化率 {best_platform['conversion_rate']:.2%}，"
                    "适合优先承接效果型内容和下一轮放量测试。"
                ),
            }
        )

    cards.append(
        {
            "title": "整体效率概览",
            "value": f"{agent_summary['conversion_rate']:.2%}",
            "description": (
                f"当前整体互动率 {agent_summary['engagement_rate']:.2%}，"
                f"CPA {agent_summary['cpa']:.2f}，可作为当前投放基准线。"
            ),
        }
    )

    return cards[:4]


def build_text_report(
    *,
    filter_summary: dict,
    agent_summary: dict,
    rule_summary: list[str],
    creator_metrics: pd.DataFrame,
    platform_summary: pd.DataFrame,
) -> str:
    """Build a lightweight text report for local download and demo delivery."""
    active_filters = filter_summary.get("active_filters", {})
    filter_text = "全部数据" if not active_filters else "；".join(
        f"{field}={','.join(values)}" for field, values in active_filters.items()
    )

    top_creator_line = "暂无达人数据"
    if not creator_metrics.empty:
        top_creator = creator_metrics.sort_values("conversions", ascending=False).iloc[0]
        top_creator_line = (
            f"{top_creator['creator_id']}，转化 {top_creator['conversions']:.0f}，"
            f"CPA {top_creator['cpa']:.2f}"
        )

    best_platform_line = "暂无平台数据"
    if not platform_summary.empty:
        best_platform = platform_summary.sort_values("conversion_rate", ascending=False).iloc[0]
        best_platform_line = (
            f"{best_platform['platform']}，转化率 {best_platform['conversion_rate']:.2%}，"
            f"CPA {best_platform['cpa']:.2f}"
        )

    lines = [
        "游戏宣发分析 Agent - 投放复盘报告",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "一、筛选范围",
        filter_text,
        "",
        "二、核心指标",
        f"总曝光：{agent_summary['total_views']:.0f}",
        f"总点击：{agent_summary['total_clicks']:.0f}",
        f"总转化：{agent_summary['total_conversions']:.0f}",
        f"总花费：{agent_summary['total_cost']:.2f}",
        f"互动率：{agent_summary['engagement_rate']:.2%}",
        f"转化率：{agent_summary['conversion_rate']:.2%}",
        f"获粉成本：{agent_summary['follow_cost']:.2f}",
        f"CPA：{agent_summary['cpa']:.2f}",
        "",
        "三、重点发现",
        f"核心扩量达人：{top_creator_line}",
        f"高转化平台：{best_platform_line}",
        "",
        "四、运营结论",
    ]
    lines.extend(f"- {line}" for line in rule_summary)
    return "\n".join(lines)
