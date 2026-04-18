from __future__ import annotations

import streamlit as st
import logging

from src.analysis import (
    build_agent_summary,
    build_platform_summary,
    coerce_numeric_columns,
    compute_kpis,
    normalize_dimension_columns,
)
from src.charts import (
    create_bar_chart,
    create_cost_conversion_chart,
    create_engagement_distribution_chart,
    create_scatter_chart,
    create_top_creators_chart,
)
from src.data_loader import load_tabular_file
from src.filters import FILTER_FIELDS, apply_filters, build_filter_options, summarize_filter_state
from src.config import get_config
from src.llm_service import GameMarketingLLMService
from src.logging_utils import configure_logging
from src.metrics import build_creator_metrics
from src.reporting import build_review_cards, build_text_report
from src.rule_summary import build_rule_based_summary
from src.validators import (
    REQUIRED_COLUMNS,
    summarize_dataset,
    summarize_required_field_issues,
    validate_required_columns,
)

st.set_page_config(
    page_title="游戏宣发分析 Agent",
    page_icon="🎮",
    layout="wide",
)

logger = logging.getLogger(__name__)


def inject_homepage_styles() -> None:
    """Inject shared styles so the homepage and analysis workspace feel like one product."""
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(255, 145, 77, 0.18), transparent 30%),
                radial-gradient(circle at top right, rgba(255, 214, 102, 0.12), transparent 28%),
                linear-gradient(180deg, #fff8ef 0%, #fffdf9 42%, #f6efe4 100%);
        }

        .hero-card {
            padding: 2.2rem 2.4rem;
            border-radius: 28px;
            background: linear-gradient(135deg, #17120f 0%, #2a2019 52%, #5a3d28 100%);
            color: #fff7ed;
            box-shadow: 0 24px 70px rgba(77, 44, 16, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.08);
            margin-bottom: 1rem;
        }

        .hero-kicker {
            display: inline-block;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            background: rgba(255, 214, 102, 0.14);
            color: #ffd88b;
            font-size: 0.85rem;
            letter-spacing: 0.04em;
            margin-bottom: 0.9rem;
        }

        .hero-title {
            font-size: 3rem;
            line-height: 1.05;
            font-weight: 800;
            margin: 0 0 0.9rem 0;
            color: #fff9f2;
        }

        .hero-desc {
            font-size: 1.03rem;
            line-height: 1.8;
            color: rgba(255, 247, 237, 0.88);
            max-width: 760px;
            margin-bottom: 1.25rem;
        }

        .hero-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 0.65rem;
        }

        .hero-tag {
            padding: 0.45rem 0.8rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.1);
            font-size: 0.88rem;
            color: #fff0da;
        }

        .section-label {
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9b5c2d;
            margin: 1.2rem 0 0.6rem 0;
            font-weight: 700;
        }

        .portfolio-card {
            background: rgba(255, 252, 247, 0.9);
            border: 1px solid rgba(150, 96, 42, 0.12);
            border-radius: 22px;
            padding: 1.25rem 1.2rem;
            box-shadow: 0 14px 35px rgba(90, 61, 40, 0.08);
            min-height: 190px;
        }

        .portfolio-card h4 {
            margin: 0 0 0.7rem 0;
            color: #3d2714;
            font-size: 1.05rem;
        }

        .portfolio-card p {
            margin: 0;
            color: #6b4b32;
            line-height: 1.7;
            font-size: 0.94rem;
        }

        .stat-strip {
            background: linear-gradient(90deg, rgba(255, 239, 220, 0.95), rgba(255, 249, 240, 0.92));
            border-radius: 20px;
            padding: 1rem 1.1rem;
            border: 1px solid rgba(178, 118, 57, 0.12);
            margin: 0.8rem 0 1.2rem 0;
        }

        .workflow-card {
            background: rgba(255, 250, 244, 0.82);
            border-left: 4px solid #d6792c;
            border-radius: 18px;
            padding: 1rem 1rem 1rem 1.1rem;
            min-height: 130px;
        }

        .workflow-card strong {
            color: #442a15;
        }

        .workspace-panel {
            background: rgba(255, 251, 246, 0.9);
            border: 1px solid rgba(150, 96, 42, 0.12);
            border-radius: 24px;
            padding: 1rem 1.1rem;
            box-shadow: 0 14px 35px rgba(90, 61, 40, 0.08);
            margin-bottom: 1rem;
        }

        .review-card {
            background: linear-gradient(180deg, rgba(255,249,241,0.98), rgba(255,243,228,0.92));
            border: 1px solid rgba(214, 121, 44, 0.16);
            border-radius: 22px;
            padding: 1.15rem 1.15rem 1rem 1.15rem;
            min-height: 170px;
            box-shadow: 0 16px 34px rgba(90, 61, 40, 0.07);
        }

        .review-card-label {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #ab622f;
            margin-bottom: 0.65rem;
            font-weight: 700;
        }

        .review-card-value {
            font-size: 1.55rem;
            line-height: 1.1;
            font-weight: 800;
            color: #3d2714;
            margin-bottom: 0.75rem;
        }

        .review-card-desc {
            font-size: 0.95rem;
            line-height: 1.7;
            color: #6b4b32;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_metric_cards(kpi_summary: dict) -> None:
    """Render the headline KPI cards shown at the top of the dashboard."""
    metrics = st.columns(4)
    metrics[0].metric("总曝光", f"{kpi_summary['total_views']:,.0f}")
    metrics[1].metric("总点击", f"{kpi_summary['total_clicks']:,.0f}")
    metrics[2].metric("总转化", f"{kpi_summary['total_conversions']:,.0f}")
    metrics[3].metric("总花费", f"{kpi_summary['total_cost']:,.2f}")

    ratio_cards = st.columns(4)
    ratio_cards[0].metric("互动率", f"{kpi_summary['engagement_rate']:.2%}")
    ratio_cards[1].metric("转化率", f"{kpi_summary['conversion_rate']:.2%}")
    ratio_cards[2].metric("获粉成本", f"{kpi_summary['follow_cost']:.2f}")
    ratio_cards[3].metric("CPA", f"{kpi_summary['cpa']:.2f}")


def render_dataset_overview(raw_df) -> None:
    """Render a compact overview of the uploaded dataset before deeper analysis."""
    st.subheader("1. 数据预览")
    st.dataframe(raw_df.head(10), use_container_width=True)

    profile = summarize_dataset(raw_df)
    overview_left, overview_right = st.columns(2)
    with overview_left:
        st.markdown("**基础信息**")
        st.write(f"行数：`{profile['row_count']}`")
        st.write(f"列数：`{profile['column_count']}`")
        st.markdown("**列名列表**")
        st.code(", ".join(profile["columns"]), language="text")
    with overview_right:
        st.markdown("**缺失值概览**")
        st.dataframe(profile["missing_values"], use_container_width=True)


def render_required_field_quality(required_field_issues) -> None:
    """Render a compact quality warning for null or blank required fields."""
    problematic = required_field_issues[required_field_issues["issue_count"] > 0]
    if problematic.empty:
        st.info("必填字段未发现空值或空白字符串，数据质量满足演示要求。")
        return

    st.warning("检测到部分必填字段存在空值或空白内容，系统会尽量兜底处理，但相关图表和结论会受数据质量影响。")
    st.dataframe(problematic, use_container_width=True)


def render_filter_summary(filter_summary: dict) -> None:
    """Show active filters and row count changes after filtering."""
    st.subheader("3. 筛选状态")
    left, right = st.columns(2)
    with left:
        st.write(f"原始记录数：`{filter_summary['raw_rows']}`")
        st.write(f"筛选后记录数：`{filter_summary['filtered_rows']}`")
    with right:
        if filter_summary["active_filters"]:
            for field, values in filter_summary["active_filters"].items():
                st.write(f"`{field}`: {', '.join(values)}")
        else:
            st.write("当前未启用筛选条件，展示全部数据。")


def render_review_cards(cards: list[dict[str, str]]) -> None:
    """Render recap cards after data upload for a more productized workspace."""
    st.subheader("5. 投放复盘卡片")
    columns = st.columns(len(cards))
    for column, card in zip(columns, cards):
        column.markdown(
            f"""
            <div class="review-card">
                <div class="review-card-label">{card['title']}</div>
                <div class="review-card-value">{card['value']}</div>
                <div class="review-card-desc">{card['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_portfolio_homepage() -> None:
    """Render a portfolio-style landing page before the user uploads data."""
    st.markdown(
        """
        <section class="hero-card">
            <div class="hero-kicker">Portfolio Project · Data Analysis + LLM</div>
            <div class="hero-title">Game Marketing Analysis Agent</div>
            <div class="hero-desc">
                一个面向游戏宣发与达人投放场景的分析 Agent 原型，
                支持从原始投放数据中自动生成字段检查、核心指标、图表分析、运营结论与自然语言问答，
                用于辅助投放复盘、达人评估与下一轮策略制定。
            </div>
            <div class="hero-tags">
                <span class="hero-tag">Streamlit</span>
                <span class="hero-tag">pandas</span>
                <span class="hero-tag">Plotly</span>
                <span class="hero-tag">OpenAI Responses API</span>
                <span class="hero-tag">Game Marketing Analytics</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    stat_left, stat_mid, stat_right = st.columns(3)
    stat_left.markdown(
        """
        <div class="stat-strip">
            <strong>输入</strong><br/>
            CSV / Excel 投放明细<br/>
            达人、平台、内容、转化、成本
        </div>
        """,
        unsafe_allow_html=True,
    )
    stat_mid.markdown(
        """
        <div class="stat-strip">
            <strong>输出</strong><br/>
            KPI 看板、图表分析、规则结论<br/>
            自然语言问答结果
        </div>
        """,
        unsafe_allow_html=True,
    )
    stat_right.markdown(
        """
        <div class="stat-strip">
            <strong>定位</strong><br/>
            面向游戏宣发场景的分析 Agent 原型<br/>
            已具备工具调用与自然语言问答能力
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-label">What This Demo Shows</div>', unsafe_allow_html=True)
    card_left, card_mid, card_right = st.columns(3)
    card_left.markdown(
        """
        <div class="portfolio-card">
            <h4>业务理解</h4>
            <p>围绕达人投放与游戏宣发场景设计字段、指标和结论口径，而不是只做通用 BI 看板。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    card_mid.markdown(
        """
        <div class="portfolio-card">
            <h4>分析闭环</h4>
            <p>从数据接入、字段校验、聚合分析、可视化诊断到规则总结与 LLM 问答形成完整流程。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    card_right.markdown(
        """
        <div class="portfolio-card">
            <h4>工程结构</h4>
            <p>读取、校验、指标、图表、总结、模型服务独立拆分，后续可平滑扩展到 tool calling 或 LangGraph。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-label">Workflow</div>', unsafe_allow_html=True)
    flow_left, flow_mid, flow_right = st.columns(3)
    flow_left.markdown(
        """
        <div class="workflow-card">
            <strong>01 数据接入</strong><br/><br/>
            上传 CSV / Excel 后，系统自动展示前 10 行、列名、行数和缺失值概览。
        </div>
        """,
        unsafe_allow_html=True,
    )
    flow_mid.markdown(
        """
        <div class="workflow-card">
            <strong>02 指标分析</strong><br/><br/>
            计算互动率、转化率、获粉成本、CPA，并从平台、达人、内容维度生成对比结果。
        </div>
        """,
        unsafe_allow_html=True,
    )
    flow_right.markdown(
        """
        <div class="workflow-card">
            <strong>03 决策输出</strong><br/><br/>
            基于规则总结和大模型问答，回答“哪些达人值得继续合作”“下一轮怎么投”等业务问题。
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "演示方式：先在左侧上传 `data/sample_data.csv` 或 `data/sample_campaign_data.csv`，页面会切换到完整分析工作台。"
    )


def main() -> None:
    """Run the Streamlit dashboard for game marketing analysis and Q&A."""
    config = get_config()
    configure_logging(config.app_log_level)
    inject_homepage_styles()
    st.title("游戏宣发分析 Agent")
    st.caption("一个面向游戏宣发与达人投放场景的分析 Agent 原型，支持从原始投放数据中自动生成字段检查、核心指标、图表分析、运营结论与自然语言问答。")
    llm_service = GameMarketingLLMService()

    with st.sidebar:
        st.header("上传数据")
        uploaded_file = st.file_uploader("支持 CSV / Excel", type=["csv", "xlsx", "xls"])
        st.markdown("推荐字段：")
        st.code(", ".join(REQUIRED_COLUMNS), language="text")
        creator_sort_by = st.selectbox(
            "达人排序方式",
            options=["conversions", "engagement_rate"],
            index=0,
            format_func=lambda value: "按转化量排序" if value == "conversions" else "按互动率排序",
        )
        creator_chart_metric = st.selectbox(
            "Top 达人柱状图",
            options=["conversions", "views"],
            index=0,
            format_func=lambda value: "按转化量展示" if value == "conversions" else "按曝光量展示",
        )
        st.markdown("LLM 问答状态：")
        if llm_service.is_configured():
            st.success(f"已配置模型：`{llm_service.model}`")
        else:
            st.warning("未连接模型服务，可先体验本地分析能力；配置 `OPENAI_API_KEY` 后可启用智能问答。")

    if uploaded_file is None:
        render_portfolio_homepage()
        return

    try:
        raw_df = load_tabular_file(uploaded_file)
    except Exception as exc:
        logger.exception("Failed to load uploaded file.")
        st.error(f"文件读取失败：{exc}")
        st.info("请优先上传 `data/sample_data.csv` 或结构一致的 CSV / Excel 文件。")
        return

    if raw_df.empty:
        logger.warning("Uploaded file contains no data rows.")
        st.error("文件读取成功，但当前表格没有数据行，暂时无法进行分析。请上传包含有效记录的 CSV 或 Excel 文件。")
        st.info("建议检查导出表格是否只有表头，或先使用项目自带样例数据进行演示。")
        return

    render_dataset_overview(raw_df)

    validation = validate_required_columns(raw_df, REQUIRED_COLUMNS)
    missing_columns = validation["missing_columns"]
    if missing_columns:
        logger.warning("Uploaded dataset is missing required columns: %s", ",".join(missing_columns))
        st.subheader("2. 字段检查")
        st.error(
            "上传数据缺少关键字段，暂时无法继续计算核心指标。\n\n"
            f"缺失字段：{', '.join(missing_columns)}"
        )
        st.info("请补齐关键字段后重新上传，字段名建议与系统要求保持一致。")
        st.stop()

    st.subheader("2. 字段检查")
    render_required_field_quality(summarize_required_field_issues(raw_df, REQUIRED_COLUMNS))

    df = coerce_numeric_columns(raw_df.copy())
    df = normalize_dimension_columns(df)
    df = compute_kpis(df)

    st.success("关键字段齐全，已完成文件读取、字段校验、数值列清洗与指标计算。")

    filter_options = build_filter_options(df)
    selected_filters = {}
    with st.sidebar:
        st.header("筛选条件")
        for field in FILTER_FIELDS:
            selected_filters[field] = st.multiselect(
                f"筛选 {field}",
                options=filter_options[field],
                default=[],
            )

    filtered_df = apply_filters(df, selected_filters)
    filter_summary = summarize_filter_state(df, filtered_df, selected_filters)
    render_filter_summary(filter_summary)

    if filtered_df.empty:
        logger.info("Active filters returned an empty dataset.")
        st.warning("当前筛选条件下没有数据，请调整平台、内容类型或达人筛选条件。")
        st.info("你可以先清空筛选条件，确认基础数据正常后再逐步缩小分析范围。")
        return

    st.subheader("4. 核心指标")
    summary = build_agent_summary(filtered_df)
    render_metric_cards(summary)

    platform_summary = build_platform_summary(filtered_df)
    creator_metrics = build_creator_metrics(filtered_df, sort_by=creator_sort_by, top_n=20)
    review_cards = build_review_cards(
        creator_metrics=creator_metrics,
        platform_summary=platform_summary,
        agent_summary=summary,
    )
    render_review_cards(review_cards)

    st.subheader("6. 平台与达人表现")
    left, right = st.columns(2)
    with left:
        st.dataframe(platform_summary, use_container_width=True)
        st.plotly_chart(
            create_bar_chart(platform_summary, x="platform", y="cpa", title="各平台 CPA"),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(
            create_bar_chart(platform_summary, x="platform", y="engagement_rate", title="各平台互动率"),
            use_container_width=True,
        )
        st.plotly_chart(
            create_scatter_chart(filtered_df, x="cost", y="conversions", color="platform", title="花费与转化分布"),
            use_container_width=True,
        )

    st.subheader("7. 达人分析结果")
    st.dataframe(creator_metrics, use_container_width=True)

    report_text = build_text_report(
        filter_summary=filter_summary,
        agent_summary=summary,
        rule_summary=build_rule_based_summary(creator_metrics),
        creator_metrics=creator_metrics,
        platform_summary=platform_summary,
    )
    st.download_button(
        "下载投放复盘报告",
        data=report_text.encode("utf-8"),
        file_name="game_marketing_report.txt",
        mime="text/plain",
    )

    st.subheader("8. 图表分析")
    chart_left, chart_right = st.columns(2)
    with chart_left:
        st.plotly_chart(
            create_top_creators_chart(creator_metrics, metric=creator_chart_metric),
            use_container_width=True,
        )
        st.plotly_chart(
            create_engagement_distribution_chart(creator_metrics),
            use_container_width=True,
        )
    with chart_right:
        st.plotly_chart(
            create_cost_conversion_chart(creator_metrics),
            use_container_width=True,
        )

    st.subheader("9. 业务结论")
    rule_summary = build_rule_based_summary(creator_metrics)
    for line in rule_summary:
        st.markdown(f"- {line}")

    st.subheader("10. 策略总结")
    st.markdown(build_agent_summary(filtered_df, as_markdown=True)["narrative"])

    st.subheader("11. 智能问答")
    user_question = st.text_area(
        "输入业务问题",
        placeholder="例如：哪些达人值得继续合作？哪些内容类型转化最好？给我下一轮投放建议。",
        height=100,
        help="问答会基于当前筛选后的数据进行分析。若未配置 API key，可先使用上方的规则结论和复盘卡片。",
    )
    if st.button("生成问答结论", type="primary"):
        result = llm_service.answer_question(
            user_question,
            agent_summary=summary,
            platform_summary=platform_summary,
            creator_metrics=creator_metrics,
            rule_summary=rule_summary,
            raw_df=filtered_df,
        )
        if result.ok:
            st.markdown(result.answer)
        else:
            st.error(result.error)
            st.info("如果你当前处于免费 API 层级，问答功能可能因额度限制不可用，但本地分析与报告下载不受影响。")

    with st.expander("预留：后续 Agent / Tool Calling 接口"):
        st.code(
            """
def run_llm_tools(dataframe, user_goal: str):
    # TODO:
    # 1. 将结构化摘要传给 LLM
    # 2. 注册图表/筛选/分组工具
    # 3. 返回自然语言分析结论
    pass
            """.strip(),
            language="python",
        )


if __name__ == "__main__":
    main()
