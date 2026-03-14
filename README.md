# tiered-equity-research

- 一个面向 OpenClaw / Codex 类智能体的结构化股票研究技能。
- 这个 skill 主要用于：上市公司研究、财报跟踪、投资备忘录、同行比较，以及带明确估值框架的研报写作。
- 建议连接Obsidian等Markdown笔记软件使用

## 这个 skill 能做什么

- 强制执行分层来源体系：
  - **Tier 1**：公司 IR 页面、财报新闻稿、年报/季报、SEC / 交易所披露
  - **Tier 2**：Finnhub、Alpha Vantage
  - **Tier 3**：StockAnalysis 类财经网站与网页搜索，仅用于辅助佐证
- 根据公司类型选择合适的估值方法，而不是对所有公司套同一套模型
- 同时支持：
  - **简版 research note**
  - **详细版 / 完整研报**
- 要求在结论、总结和最终判断部分尽量使用更专业的研报措辞
- 内置首次使用时的 Finnhub 配置检查，以及研报深度前置澄清规则

## 仓库结构

```text
.
├── SKILL.md
├── references/
│   ├── data-source-setup.md
│   ├── local-data-recipes.md
│   ├── report-structure-guidance.md
│   ├── report-template.md
│   ├── research-standards.md
│   └── valuation-framework.md
└── scripts/
    ├── alphavantage_query.py
    └── valuation_models.py
```

## 关键行为说明

### 1. 来源纪律

这个 skill 的核心原则之一是：**重要结论尽量锚定官方来源**。只要 Tier 1 能覆盖，就不要让低等级来源决定核心判断。

### 2. 研报结构可扩展，不机械套模板

默认模板被视为**核心覆盖清单**，不是必须逐字照搬的显性目录。

如果标的更复杂，或者用户明确要求 `完整研报`，skill 会扩展为更接近卖方研报的完整结构。

### 3. 首次使用前会检查 Finnhub 配置

在首次调用、或 Finnhub 是否已配置不明确时，skill 会先要求用户确认 / 配置 Finnhub API，再使用 Finnhub 支撑 Tier 2 数据。

### 4. 起草前先做必要澄清

如果用户请求信息不完整，skill 会先澄清：
- 目标公司 / ticker 是否准确
- 用户要的是 **简版** 还是 **详细版 / 完整研报**

## 数据依赖

### Finnhub

相关 Finnhub 工作流要求 API key 在本仓库外部配置好。

支持两种方式：
- 环境变量：`FINNHUB_API_KEY`
- 本地文件：`skills/finnhub-stock/scripts/api_key.txt`

### Alpha Vantage

辅助脚本支持：
- 环境变量：`ALPHAVANTAGE_API_KEY`
- 本地 workspace 配置：`config/mcporter.json`

## 安全说明

**不要**把 API key 或本地敏感配置提交到这个仓库。

这个仓库应只包含：
- skill 说明文件
- references 文档
- 辅助脚本

不应包含：
- API key
- `.env` 文件
- 带密钥的本地配置
- 缓存或生成文件

## 典型使用场景

- `做一篇 INTC 完整研报`
- `分析 NVDA 最新财报影响`
- `比较 AMD、NVDA、INTC 的估值框架`
- `给我一篇详细的美股公司研究报告`
- `判断某只股票当前估值是否合理`

## 打包

如果你想在本地生成 `.skill` 文件，请在 skill 目录下使用 OpenClaw 的打包脚本进行打包。

## License

暂未指定许可证。
