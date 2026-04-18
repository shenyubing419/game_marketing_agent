from __future__ import annotations

import pandas as pd


def build_rule_based_summary(creator_metrics: pd.DataFrame) -> list[str]:
    """Generate concise operator-facing conclusions from creator-level metrics."""
    if creator_metrics.empty:
        return ["当前数据量不足，暂时无法形成稳定的达人投放结论。"]

    ranked_by_conversion = creator_metrics.sort_values("conversions", ascending=False)
    ranked_by_engagement = creator_metrics.sort_values("engagement_rate", ascending=False)

    top_creator = ranked_by_conversion.iloc[0]
    top_engagement_creator = ranked_by_engagement.iloc[0]

    low_efficiency_pool = creator_metrics[
        (creator_metrics["cost"] > creator_metrics["cost"].median())
        & (creator_metrics["conversions"] <= creator_metrics["conversions"].median())
    ]
    low_efficiency_creator = (
        low_efficiency_pool.sort_values("cpa", ascending=False).iloc[0]
        if not low_efficiency_pool.empty
        else ranked_by_conversion.sort_values("cpa", ascending=False).iloc[0]
    )

    high_potential_pool = creator_metrics[
        (creator_metrics["engagement_rate"] >= creator_metrics["engagement_rate"].median())
        & (creator_metrics["conversion_rate"] >= creator_metrics["conversion_rate"].median())
    ]
    high_potential_creator = (
        high_potential_pool.sort_values("conversions", ascending=False).iloc[0]
        if not high_potential_pool.empty
        else top_creator
    )

    conclusions = [
        (
            f"`{top_creator['creator_id']}` 当前贡献最高转化量，累计转化 `{top_creator['conversions']:.0f}`，"
            f"建议继续承接核心预算，优先复用已验证有效的内容结构。"
        ),
        (
            f"`{top_engagement_creator['creator_id']}` 的互动率达到 `{top_engagement_creator['engagement_rate']:.2%}`，"
            "说明内容吸引力较强，适合继续测试更强引导链路，放大互动到点击和转化的传导效率。"
        ),
        (
            f"`{low_efficiency_creator['creator_id']}` 当前呈现高投入低产出特征，"
            f"CPA 为 `{low_efficiency_creator['cpa']:.2f}`，建议收紧预算，优先复盘选题、人群匹配与落地页承接。"
        ),
        (
            f"`{high_potential_creator['creator_id']}` 同时具备较好的互动与转化表现，"
            "适合作为下一轮达人扩量和素材复制的优先样本。"
        ),
    ]

    if len(creator_metrics) >= 5:
        conclusions.append(
            "整体来看，达人表现分化已经出现，后续投放建议按“高转化稳投、强互动培育、低效率淘汰”三层策略推进。"
        )

    return conclusions[:5]
