from __future__ import annotations

import json
from dataclasses import dataclass
import logging

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - dependency availability differs by environment
    OpenAI = None

from src.config import get_config
from src.qa_tools import ToolContext, execute_tool, get_tool_definitions

logger = logging.getLogger(__name__)


@dataclass
class LLMAnswerResult:
    """Normalized result returned by the LLM service layer."""
    ok: bool
    answer: str
    error: str | None = None
    model: str | None = None


class GameMarketingLLMService:
    """Encapsulate model access so the UI can later swap to tool calling or LangGraph."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        config = get_config()
        self.api_key = api_key or config.openai_api_key
        self.model = model or config.openai_model
        self.client = OpenAI(api_key=self.api_key) if self.api_key and OpenAI else None

    def is_configured(self) -> bool:
        """Return whether both SDK and API key are available."""
        return bool(self.api_key and OpenAI)

    def answer_question(
        self,
        question: str,
        *,
        agent_summary: dict,
        platform_summary,
        creator_metrics,
        rule_summary: list[str],
        raw_df,
    ) -> LLMAnswerResult:
        """Answer a business question by letting the model select and call analytics tools."""
        if not question.strip():
            return LLMAnswerResult(ok=False, answer="", error="请输入一个业务问题后再发起问答。")

        if not self.is_configured():
            logger.warning("LLM service requested without valid SDK/API key configuration.")
            return LLMAnswerResult(
                ok=False,
                answer="",
                error=self._build_not_configured_message(),
                model=self.model,
            )

        tool_context = ToolContext(
            raw_df=raw_df,
            agent_summary=agent_summary,
            rule_summary=rule_summary,
        )
        prompt = self._build_user_prompt(
            question=question,
            agent_summary=agent_summary,
            available_tools=["get_top_creators", "get_content_type_performance", "get_platform_comparison", "get_overall_context"],
        )

        try:
            logger.info("Starting tool-routed LLM answer generation.")
            response = self.client.responses.create(
                model=self.model,
                instructions=self._build_system_prompt(),
                input=prompt,
                tools=get_tool_definitions(),
                tool_choice="auto",
                parallel_tool_calls=False,
                text={"verbosity": "low"},
            )
            final_text = self._run_tool_loop(response, tool_context)
            return LLMAnswerResult(ok=True, answer=final_text.strip(), model=self.model)
        except Exception as exc:
            logger.exception("LLM request failed.")
            return LLMAnswerResult(
                ok=False,
                answer="",
                error=f"模型调用失败：{exc}",
                model=self.model,
            )

    def _build_system_prompt(self) -> str:
        """Define the response style and reporting perspective for the model."""
        return (
            "你是一名游戏宣发投放分析顾问。"
            "你可以根据问题自行决定是否调用工具。"
            "优先通过工具获取证据，再输出业务判断、依据和可执行建议。"
            "语气像投放复盘报告，简洁、明确，不要写成技术日志。"
            "如果问题超出当前数据范围，要明确说明结论仅基于当前筛选后的数据。"
        )

    def _build_user_prompt(
        self,
        *,
        question: str,
        agent_summary: dict,
        available_tools: list[str],
    ) -> str:
        """Build the initial user prompt for tool-routed question answering."""
        return "\n\n".join(
            [
                f"用户问题：{question}",
                f"当前整体摘要：{agent_summary}",
                f"可用工具：{', '.join(available_tools)}",
                (
                    "请先判断问题需要哪些工具。"
                    "如果需要证据，请调用最合适的工具，不要臆断。"
                    "最终请输出中文回答，优先直接回答问题；"
                    "如果适合，请补充 2-4 条建议。"
                ),
            ]
        )

    def _run_tool_loop(self, initial_response, tool_context: ToolContext) -> str:
        """Execute model-requested tools and continue until the model returns final text."""
        response = initial_response
        for _ in range(4):
            tool_outputs = []
            for item in getattr(response, "output", []):
                if getattr(item, "type", None) != "function_call":
                    continue
                arguments = json.loads(item.arguments or "{}")
                logger.info("Executing tool call: %s", item.name)
                output = execute_tool(item.name, arguments, tool_context)
                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": output,
                    }
                )

            if not tool_outputs:
                return response.output_text or "模型未返回有效内容。"

            response = self.client.responses.create(
                model=self.model,
                previous_response_id=response.id,
                input=tool_outputs,
                instructions=self._build_system_prompt(),
                tools=get_tool_definitions(),
                tool_choice="auto",
                parallel_tool_calls=False,
                text={"verbosity": "low"},
            )

        return response.output_text or "模型在多轮工具调用后未返回最终答案。"

    def _build_not_configured_message(self) -> str:
        """Return a friendly setup hint for missing SDK or API key scenarios."""
        if OpenAI is None:
            return "未安装 `openai` SDK。请先执行 `pip install -r requirements.txt`，再配置 `OPENAI_API_KEY`。"
        return "未检测到 `OPENAI_API_KEY`。请先配置 API Key，再使用智能问答功能。"
