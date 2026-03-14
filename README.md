# tiered-equity-research

A structured equity research skill for OpenClaw / Codex-style agents.

This skill is designed for listed-company research, earnings follow-ups, investment memos, peer comparison, and valuation-driven writeups with explicit source discipline.

## What this skill does

- Prioritizes a strict source hierarchy:
  - **Tier 1**: company IR pages, earnings releases, annual/quarterly reports, SEC / exchange filings
  - **Tier 2**: Finnhub, Alpha Vantage
  - **Tier 3**: StockAnalysis-like finance sites and web search for corroboration only
- Chooses valuation methods based on company type instead of forcing one default model
- Supports both:
  - **brief research notes**
  - **expanded full reports**
- Encourages professional research wording in conclusions and final judgments
- Includes first-use gating for Finnhub setup and output-depth clarification rules

## Repository structure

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

## Key behavior

### 1. Source discipline

The skill is built around a hard rule: material claims should be anchored in official sources whenever possible.

### 2. Flexible report structure

The default template is treated as a **minimum coverage checklist**, not a rigid visible outline. For complex names or `完整研报` requests, the skill can expand into a fuller sell-side-style structure.

### 3. First-use setup gate

On first use, or when Finnhub readiness is unknown, the skill should first ask the user to confirm/configure the Finnhub API before relying on Finnhub-backed Tier 2 data.

### 4. Clarification before drafting

If the request is underspecified, the skill should clarify:
- the intended company / ticker
- whether the user wants a **简版** or **详细版 / 完整研报**

## Data dependencies

### Finnhub

The related Finnhub workflow expects a local API key to be configured outside this repo.

Supported configuration paths:
- environment variable: `FINNHUB_API_KEY`
- local file: `skills/finnhub-stock/scripts/api_key.txt`

### Alpha Vantage

The helper script supports:
- environment variable: `ALPHAVANTAGE_API_KEY`
- local workspace config via `config/mcporter.json`

## Security note

Do **not** commit API keys or local secrets to this repository.

This repo should contain only:
- the skill instructions
- references
- helper scripts

It should not contain:
- API keys
- `.env` files
- local config with embedded secrets
- generated cache files

## Typical use cases

- `做一篇 INTC 完整研报`
- `分析 NVDA 最新财报影响`
- `比较 AMD、NVDA、INTC 的估值框架`
- `给我一篇详细的美股公司研究报告`
- `判断某只股票当前估值是否合理`

## Packaging

If you want to build a `.skill` artifact locally, package the skill from the skill directory with OpenClaw's packaging script.

## License

No license specified yet.
