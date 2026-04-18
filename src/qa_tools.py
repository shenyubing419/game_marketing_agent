from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.metrics import build_creator_metrics, build_dimension_metrics


@dataclass
class ToolContext:
    """Shared context passed to tool functions during a question-answer turn."""

    raw_df: pd.DataFrame
    agent_summary: dict
    rule_summary: list[str]


def get_tool_definitions() -> list[dict[str, Any]]:
    """Return OpenAI function-tool schemas for analytics-oriented question answering."""
    return [
        {
            "type": "function",
            "name": "get_top_creators",
            "description": "获取达人表现排行，适合回答值得继续合作的达人、达人转化表现、达人互动表现等问题。",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "sort_by": {
                        "type": "string",
                        "enum": ["conversions", "engagement_rate", "views", "cpa", "conversion_rate"],
                        "description": "达人排序指标。",
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "返回前 N 个达人，建议 3-10。",
                    },
                },
                "required": ["sort_by", "top_n"],
                "additionalProperties": False,
            },
        },
        {
            "type": "function",
            "name": "get_content_type_performance",
            "description": "获取内容类型表现，适合回答哪类内容转化最好、哪类内容更适合扩量等问题。",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "sort_by": {
                        "type": "string",
                        "enum": ["conversions", "engagement_rate", "views", "cpa", "conversion_rate"],
                        "description": "内容类型排序指标。",
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "返回前 N 个内容类型。",
                    },
                },
                "required": ["sort_by", "top_n"],
                "additionalProperties": False,
            },
        },
        {
            "type": "function",
            "name": "get_platform_comparison",
            "description": "获取平台对比结果，适合回答平台投放效率、平台转化表现、平台预算分配等问题。",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "sort_by": {
                        "type": "string",
                        "enum": ["conversions", "engagement_rate", "views", "cpa", "conversion_rate", "cost"],
                        "description": "平台排序指标。",
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "返回前 N 个平台。",
                    },
                },
                "required": ["sort_by", "top_n"],
                "additionalProperties": False,
            },
        },
        {
            "type": "function",
            "name": "get_overall_context",
            "description": "获取整体投放摘要与当前规则总结，适合回答下一轮投放建议、整体策略等综合问题。",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
        },
    ]


def execute_tool(name: str, arguments: dict[str, Any], context: ToolContext) -> str:
    """Execute a supported analytics tool and return a JSON-serialized result."""
    handlers = {
        "get_top_creators": _get_top_creators,
        "get_content_type_performance": _get_content_type_performance,
        "get_platform_comparison": _get_platform_comparison,
        "get_overall_context": _get_overall_context,
    }
    if name not in handlers:
        raise ValueError(f"未知工具：{name}")
    result = handlers[name](arguments, context)
    return json.dumps(result, ensure_ascii=False)


def _get_top_creators(arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
    sort_by = arguments.get("sort_by", "conversions")
    top_n = int(arguments.get("top_n", 5))
    creator_metrics = build_creator_metrics(context.raw_df, sort_by=sort_by, top_n=top_n)
    return {
        "tool": "get_top_creators",
        "sort_by": sort_by,
        "top_n": top_n,
        "results": creator_metrics.to_dict(orient="records"),
    }


def _get_content_type_performance(arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
    sort_by = arguments.get("sort_by", "conversions")
    top_n = int(arguments.get("top_n", 5))
    content_metrics = build_dimension_metrics(context.raw_df, group_field="content_type", sort_by=sort_by, top_n=top_n)
    return {
        "tool": "get_content_type_performance",
        "sort_by": sort_by,
        "top_n": top_n,
        "results": content_metrics.to_dict(orient="records"),
    }


def _get_platform_comparison(arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
    sort_by = arguments.get("sort_by", "conversions")
    top_n = int(arguments.get("top_n", 5))
    platform_metrics = build_dimension_metrics(context.raw_df, group_field="platform", sort_by=sort_by, top_n=top_n)
    return {
        "tool": "get_platform_comparison",
        "sort_by": sort_by,
        "top_n": top_n,
        "results": platform_metrics.to_dict(orient="records"),
    }


def _get_overall_context(arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
    return {
        "tool": "get_overall_context",
        "agent_summary": context.agent_summary,
        "rule_summary": context.rule_summary,
    }
