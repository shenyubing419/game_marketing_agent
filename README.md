# Game Marketing Analysis Agent

一个面向游戏宣发与达人投放场景的分析 Agent 原型。  
项目支持从原始投放数据中自动生成字段检查、核心指标、图表分析、运营结论与自然语言问答，用于辅助投放复盘、达人评估与下一轮策略制定。

## 项目亮点

- 面向真实业务字段设计：围绕达人投放、内容分发、转化成本等核心指标搭建分析闭环
- 低门槛演示：上传 `CSV / Excel` 即可完成预览、校验、聚合、图表和问答
- 结构可扩展：数据读取、校验、指标、图表、规则总结、LLM 服务已模块化拆分
- 已具备 Agent 雏形：当前支持工具调用式问答，后续可平滑扩展为更完整的 tool calling / LangGraph 工作流

## 核心功能

- 上传 `CSV / XLSX / XLS` 数据文件
- 自动展示前 10 行、列名、行数、缺失值概览
- 校验关键字段是否完整
- 计算核心指标：
  - `engagement_rate = (likes + comments + shares) / views`
  - `conversion_rate = conversions / clicks`
  - `follow_cost = cost / follows_gained`
  - `cpa = cost / conversions`
- 输出平台分析、达人分析、图表分析和规则型业务总结
- 支持自然语言问答，例如：
  - `哪些达人值得继续合作？`
  - `哪些内容类型转化最好？`
  - `给我下一轮投放建议`

## 推荐字段

```text
creator_id, platform, content_type, views, likes, comments, shares, clicks, conversions, follows_gained, cost
```

## 运行方式

```bash
cd /home/shenyb/code/game_marketing_agent
pip install -r requirements.txt
streamlit run app.py
```

启动后可先上传：
- `data/sample_data.csv`
- 或 `data/sample_campaign_data.csv`

## OpenAI 配置

智能问答功能依赖 `OPENAI_API_KEY`。如果没有配置，页面会提示问答不可用，但数据分析功能仍可正常运行。

```bash
cp .env.example .env
# 编辑 .env，填入你的 OPENAI_API_KEY
streamlit run app.py
```

说明：
- 默认模型为 `gpt-5-mini`，适合演示场景下的低延迟问答
- 你也可以替换为账户中可用的其他模型
- 当前接入方式使用 OpenAI Responses API，后续可升级为 function calling / tool calling
- 项目通过 `python-dotenv` 支持本地 `.env` 配置，`.env` 不应提交到 GitHub

## 项目结构

```text
game_marketing_agent/
├── app.py
├── requirements.txt
├── README.md
├── render.yaml
├── pytest.ini
├── .env.example
├── data/
│   ├── sample_data.csv
│   └── sample_campaign_data.csv
├── tests/
│   ├── test_analysis_pipeline.py
│   └── test_data_loader_and_llm.py
└── src/
    ├── analysis.py
    ├── charts.py
    ├── config.py
    ├── data_loader.py
    ├── filters.py
    ├── llm_service.py
    ├── logging_utils.py
    ├── metrics.py
    ├── qa_tools.py
    ├── reporting.py
    ├── rule_summary.py
    └── validators.py
```

各模块职责：
- `app.py`：Streamlit 页面编排与交互入口
- `data_loader.py`：文件读取与异常处理
- `validators.py`：字段检查与数据概览
- `metrics.py`：达人 / 平台 / 内容维度指标聚合与 KPI 计算
- `charts.py`：图表生成
- `rule_summary.py`：规则型业务结论生成
- `llm_service.py`：大模型问答接口层
- `config.py`：环境变量与运行配置
- `logging_utils.py`：日志初始化
- `qa_tools.py`：模型可调用的分析工具层
- `reporting.py`：复盘卡片与下载报告生成
- `analysis.py`：通用分析清洗与整体摘要

## 示例问题

- 哪些达人值得继续合作？
- 哪个平台的投放效率更高？
- 哪些内容类型转化最好？
- 当前预算分配是否合理？
- 给我下一轮投放建议

## 本地演示建议

- 演示数据：优先使用 `data/sample_data.csv`
- 演示目标：展示从原始投放明细到指标、图表、规则结论和自然语言问答的完整流程
- 演示路径：
  - 上传样例数据，展示字段检查与核心指标
  - 切换达人排序方式和 Top 达人图表指标
  - 说明规则结论如何定位高效达人和低效达人
  - 输入自然语言问题，演示问答能力

## 示例问题与预期用途

- `哪些达人值得继续合作？`
  用于快速识别高转化、较高互动或更适合继续放量的达人。
- `哪些内容类型转化最好？`
  用于判断下一轮素材与内容方向应该向哪类内容倾斜。
- `给我下一轮投放建议`
  用于综合当前达人效率、平台表现和内容类型结果，输出下一轮投放策略。

## 稳定性验收清单

- `CSV` 上传：通过
- `XLSX` 上传：通过
- 不上传文件：停留在首页引导态，不报错
- 缺少关键字段：会在页面中提示缺失字段并停止后续分析
- 空文件或空表：会给出友好提示，不进入分析流程
- 必填字段空值 / 空白：页面会提示问题字段；数值列空值 / 非数值会在清洗时转为 `0`，维度列空值会回填为占位文案
- 除零场景：互动率、转化率、获粉成本、`CPA` 均有保护，不会出现报错或 `inf`
- 图表空数据：返回占位图，不会因空结果中断页面
- 未配置 `OPENAI_API_KEY`：问答功能会提示未配置，但其他功能可正常使用

## 测试

```bash
cd /home/shenyb/code/game_marketing_agent
pytest
```

当前测试覆盖：
- CSV / XLSX 读取
- 缺字段校验
- 必填字段空值 / 空白统计
- 筛选联动
- 核心指标与聚合结果
- 除零保护与维度空值兜底
- 图表空数据占位
- 报告生成
- 未配置 API key 的 LLM 降级路径

## GitHub 与部署

### 推送到 GitHub

```bash
cd /home/shenyb/code/game_marketing_agent
git init
git add .
git commit -m "init game marketing agent"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

注意：
- `.env` 不要提交，仓库里只保留 `.env.example`
- 如果 API key 泄露，必须到 OpenAI 平台删除并重建

### 部署到 Streamlit Community Cloud

根据 Streamlit 官方文档，你需要从 Community Cloud 工作区点击 `Create app`，选择 GitHub 仓库、分支和入口文件 `app.py`；可在 Advanced settings 里配置 Python 版本与 Secrets。  
官方文档：
- Deploy your app on Community Cloud: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- Secrets management: https://docs.streamlit.io/develop/concepts/connections/secrets-management

Secrets 示例：

```toml
OPENAI_API_KEY="your_api_key"
OPENAI_MODEL="gpt-5-mini"
APP_ENV="production"
APP_LOG_LEVEL="INFO"
```

### 部署到 Render

仓库里已提供 [render.yaml](/home/shenyb/code/game_marketing_agent/render.yaml)。  
按 Render 官方文档，创建 Web Service 后可以直接连接 GitHub 仓库，Render 会执行：
- Build Command: `pip install -r requirements.txt`
- Start Command: `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`

你还需要在 Render 控制台配置环境变量：
- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `APP_ENV=production`
- `APP_LOG_LEVEL=INFO`

官方文档：
- Render Web Services: https://render.com/docs/web-services
- Render environment variables: https://render.com/docs/environment-variables

## 适合展示的产品描述

一个面向游戏宣发投放场景的分析 Agent 原型，能够把原始投放数据自动转成指标看板、运营结论，并通过工具调用式问答生成自然语言决策建议。

## 后续扩展方向

- 增加 `platform / content_type / creator_id` 多维筛选
- 引入字段映射能力，兼容非标准表头
- 将问答升级为 tool calling，支持按问题动态调用图表、聚合和筛选函数
- 接入 LangGraph，构建更完整的分析 Agent 工作流
