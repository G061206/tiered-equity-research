# Local Data Recipes

Use this file when you need concrete commands, local paths, or reminders about existing workspace resources.

## 1. Official-source collection

### Search patterns

Use web search to locate primary materials first:

- `<company> investor relations`
- `<ticker> 10-K site:sec.gov`
- `<ticker> 10-Q site:sec.gov`
- `<company> earnings release investor relations`
- `<company> annual report pdf`
- `<company> investor presentation pdf`

### What to extract from Tier 1

Prioritize:
- Business description
- Segment mix
- Geographic mix
- Latest quarter results
- Guidance
- Risk factors
- Management commentary
- Capital allocation updates

## 2. Finnhub

Before using Finnhub in a fresh install or unknown environment, read `references/data-source-setup.md` and confirm the API key is configured.

### Use the existing local Finnhub script

```bash
python3 /root/.openclaw/workspace/skills/finnhub-stock/scripts/finnhub_stock.py analyze --symbol NVDA --news-days 30 --news-limit 8
python3 /root/.openclaw/workspace/skills/finnhub-stock/scripts/finnhub_stock.py --json quote --symbol NVDA
python3 /root/.openclaw/workspace/skills/finnhub-stock/scripts/finnhub_stock.py --json profile --symbol NVDA
python3 /root/.openclaw/workspace/skills/finnhub-stock/scripts/finnhub_stock.py --json earnings --symbol NVDA --limit 8
python3 /root/.openclaw/workspace/skills/finnhub-stock/scripts/finnhub_stock.py --json company-news --symbol NVDA --days 30 --limit 10
```

### Best use inside this research skill

- `quote`: current price snapshot
- `profile`: exchange / country / industry / website / market cap
- `earnings`: recent EPS surprises
- `company-news`: recent company-specific headlines
- `analyze`: first-pass situation scan

### Local reference docs

- `/root/.openclaw/workspace/skills/finnhub-stock/references/free-tier-stock-endpoints.md`
- `/root/.openclaw/workspace/openclaw-workspace/Finnhub API 股票数据技术文档.md`

### Practical guardrails

- Finnhub free tier is rate-limited.
- Prefer a few larger pulls over many tiny requests.
- Use Finnhub for speed, but confirm material claims with Tier 1 when possible.

## 3. Alpha Vantage

### Use the bundled wrapper in this skill

```bash
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py GLOBAL_QUOTE symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py OVERVIEW symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py INCOME_STATEMENT symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py BALANCE_SHEET symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py CASH_FLOW symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py EARNINGS symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py EARNINGS_ESTIMATES symbol=NVDA
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py NEWS_SENTIMENT tickers=NVDA sort=LATEST limit=10 --limit-feed 5
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py TIME_SERIES_DAILY symbol=NVDA outputsize=compact
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/alphavantage_query.py EARNINGS_CALL_TRANSCRIPT symbol=NVDA quarter=2026Q4
```

### Best use inside this research skill

- `GLOBAL_QUOTE`: low-frequency latest quote cross-check
- `OVERVIEW`: company overview and key valuation fields
- `INCOME_STATEMENT` / `BALANCE_SHEET` / `CASH_FLOW`: historical fundamentals
- `EARNINGS` / `EARNINGS_ESTIMATES`: earnings history and estimate context
- `NEWS_SENTIMENT`: news discovery and sentiment color
- `EARNINGS_CALL_TRANSCRIPT`: management commentary support
- `TIME_SERIES_DAILY`: compact daily price history
- `SYMBOL_SEARCH`: ticker resolution when needed

### Local reference docs

- `/root/.openclaw/workspace/openclaw-workspace/技术文档/Alpha Vantage 免费版 API 功能总结（2026-03-14）.md`
- `/root/.openclaw/workspace/config/mcporter.json`

### Practical guardrails

- Alpha Vantage free tier is much tighter than Finnhub.
- Treat it as a low-frequency enrichment layer.
- Reuse the same pull across the whole report instead of repeating calls.
- Favor `OVERVIEW`, one statements pull set, and one event/news pull rather than many experiments.

## 4. Valuation calculator

### Use the bundled valuation script when arithmetic matters

```bash
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/valuation_models.py dcf \
  --fcff0 1000 \
  --growth 0.15,0.12,0.10,0.08,0.06 \
  --wacc 0.10 \
  --terminal-growth 0.03 \
  --net-debt 500 \
  --shares 100

python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/valuation_models.py reverse-dcf \
  --price 120 \
  --shares 100 \
  --net-debt 500 \
  --revenue0 2000 \
  --years 5 \
  --margin-start 0.05 \
  --margin-target 0.18 \
  --tax-rate 0.21 \
  --sales-to-capital 2.0 \
  --wacc 0.11 \
  --terminal-growth 0.03

python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/valuation_models.py trading-comps \
  --multiple-kind ev-revenue \
  --metric 3500 \
  --multiple 6.5 \
  --net-debt 300 \
  --shares 120

python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/valuation_models.py residual-income \
  --book-value-ps 42 \
  --roe 0.14,0.135,0.13 \
  --cost-of-equity 0.10 \
  --payout 0.35 \
  --terminal-roe 0.125 \
  --terminal-growth 0.04
```

### SOTP example

Create a small JSON file and pass it to `sotp`:

```json
{
  "segments": [
    {"name": "Cloud", "basis": "ev", "metric": 1800, "multiple": 8.0},
    {"name": "Ads", "basis": "ev", "metric": 900, "multiple": 12.0},
    {"name": "Investments", "basis": "equity", "value": 1200}
  ],
  "corporate_cost_value": 500,
  "net_debt": 800,
  "shares": 250,
  "holdco_discount": 0.10
}
```

```bash
python3 /root/.openclaw/workspace/skills/tiered-equity-research/scripts/valuation_models.py sotp --json-file /tmp/sotp_case.json
```

### Guardrails

- The script is for repeatable math, not for deciding assumptions.
- State every assumption in the report.
- If the output depends on shaky inputs, say so and keep the narrative cautious.

## 5. Tier 3 corroboration

Use these only after Tier 1 and Tier 2 are in place.

### Typical uses

- StockAnalysis: peer multiples, financial summary pages, quick peer discovery
- Macrotrends / CompaniesMarketCap: long-range context checks
- General web search: discovering official pages or reputable secondary writeups

### Rules

- Tier 3 must not be the sole source for a material claim.
- If Tier 3 gives a useful number, try to trace it back to Tier 1 or Tier 2.
- If you cannot trace it back, treat it as context only.

## 6. Efficient report build pattern

For a normal full report, a good sequence is:

1. Resolve ticker and market.
2. Pull 2–4 Tier 1 documents/pages.
3. Run one Finnhub first-pass pull.
4. Run 1–3 Alpha Vantage calls only if they add value beyond Finnhub and Tier 1.
5. If valuation is needed, choose the model from `references/valuation-framework.md` and run the valuation script only after the inputs are verified.
6. Use one or two Tier 3 pages for peer/valuation corroboration.
7. Draft with explicit dates and source grouping.
