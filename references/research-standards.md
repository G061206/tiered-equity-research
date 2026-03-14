# Research Standards

Use these standards whenever the report may influence an investment judgment.

## 1. Source hierarchy

### Tier 1: highest credibility

Use first whenever available.

- Company official website
- Investor-relations page
- Earnings release
- Annual report / quarterly report
- Shareholder letter / investor presentation
- SEC filings: 10-K, 10-Q, 8-K, 20-F, 6-K, DEF 14A, S-1, etc.
- Exchange filings and official announcements
- Official regulator or exchange notices

Typical use:
- Business model
- Segment structure
- Guidance
- Major contracts / acquisitions / product launches
- Capital allocation
- Risk factors
- Management commentary

### Tier 2: structured secondary data

Use to speed up fact collection and cross-checking.

- Finnhub
- Alpha Vantage

Typical use:
- Current quote / market status
- Company profile snapshot
- Statements and earnings history
- News and transcript discovery
- Earnings calendar / event screening
- Low-frequency historical price context

### Tier 3: corroboration only

Never let these be the sole basis for a core thesis.

- StockAnalysis
- Macrotrends
- CompaniesMarketCap
- Nasdaq market-data pages
- Yahoo Finance
- General web search results
- Other public finance portals

Typical use:
- Peer multiple snapshots
- Quick ratio cross-checks
- Market-cap ranking context
- Discovering where to look next

## 2. Conflict resolution

1. If Tier 1 conflicts with any lower tier, use Tier 1.
2. If Tier 2 conflicts internally, check the period definition first, then verify against Tier 1.
3. Tier 3 can support a claim but cannot overrule Tier 1 or Tier 2.
4. If the conflict cannot be resolved quickly, state the discrepancy in the note.

## 3. Freshness rules

Do not treat all data as equally fresh. Use the report date as the anchor.

### Price / market cap / valuation multiples
- Prefer same-day or latest completed trading session.
- If the market is closed, state the latest session date.
- Do not mix price from one date with peer multiples from a materially different date without saying so.

### Earnings / guidance / operating metrics
- Prefer the latest reported quarter and the latest active company guidance.
- Older quarters can provide trend context, but must not be described as current conditions.
- If management has updated guidance after the last earnings release, use the latest official update.

### Company events and news
- Prefer the last 30 days for short-term event calls.
- Prefer the last 90 days for active thesis-building unless the event is clearly still live.
- Older events belong in background context only if they still affect the thesis.

### Filings and risk factors
- Annual and quarterly filings remain valid as structural evidence until superseded.
- Still note the filing date and form type.

### Industry data / market share / channel checks
- Prefer data from the last 12 months.
- If using older industry data, explain why it is still relevant.

## 4. Event credibility gate

Only include a material event in the core thesis if at least one of the following is true:

- It appears in an official release or filing.
- It is reported by a highly credible outlet and also corroborated elsewhere.
- It is visible in structured official data with a clear date and context.

Treat these as insufficient on their own:

- Anonymous-source rumor without official confirmation
- Social media posts
- Forum threads
- Low-quality blog posts
- Copy-aggregated articles with no original sourcing

## 5. Numeric-data rules

- Every important number needs a period or an as-of date.
- Every important number needs a source path in the final source section.
- Do not guess revenue, margins, EPS, FCF, guidance, or valuation multiples.
- If the number cannot be verified quickly, write `未核实` or `暂无可靠数据`.
- Be careful with fiscal-year labels versus calendar-year labels.

## 6. Rating and target-price rules

### Rating

Use a direct rating only when the thesis and evidence are clear enough.

Suggested labels:
- 买入
- 增持
- 中性
- 减持
- 卖出
- 暂不评级

### Target price

Give a target price only when:
- the valuation method is explicit,
- the base metric is verified,
- the time basis is clear,
- the assumptions are defendable,
- and the chosen model matches the company type.

If any of these are missing, write `暂不设目标价`.

## 7. Minimum support for valuation

A valuation section should usually include:

- Chosen method: DCF, Reverse DCF, SOTP, Residual Income, P/B, comps, etc.
- Why the chosen method fits this company type
- Time basis: LTM, current FY, next FY, 12-month target, or another stated basis
- Key assumption source: company guidance, public structured data, or conservative internal assumption clearly labeled as judgment
- Reason for peer-set selection when a comps cross-check is used

## 8. Valuation-model selection rules

Use the following default mapping unless the case clearly demands an exception:

### A. Profitable, cash-flow-stable, non-financial / non-resource / non-real-estate company with visible medium-term growth
- Primary: `DCF`
- Secondary: `trading comps`
- Why: intrinsic cash generation is forecastable enough to anchor fair value.

### B. High-growth company where EV/Revenue is the market convention and current margins are unstable
- Primary: `Reverse DCF`
- Secondary: `EV/Revenue comps`
- Why: the key analytical question is often what expectations are already embedded in the price.

### C. Multi-business company with strong segment disclosure
- Primary: `SOTP`
- Secondary: `group-level comps`
- Why: different segments deserve different valuation methods.

### D. Bank / insurance
- Primary: `Residual Income` or `P/B`
- Why: book value and normalized return on equity are the valuation anchor.

### Precedence
- Bank / insurance overrides industrial-company methods.
- SOTP overrides plain DCF when segment economics are different and disclosure is good enough.
- Reverse DCF overrides plain DCF when the market primarily values the company on EV/Revenue and margins are not yet mature.

## 9. Model-specific guardrails

### DCF
- Use FCFF or a clearly bridged operating-cash-flow framework.
- Keep `discount rate > terminal growth`.
- Do not let terminal value dominate because of heroic perpetual-growth assumptions.

### Reverse DCF
- State exactly what variable is being solved for: revenue CAGR, margin, or another expectation.
- Cross-check the implied path against guidance, unit economics, and industry history.
- Do not let reverse DCF stand alone without a market-multiple cross-check.

### SOTP
- Use only when segment disclosure is truly adequate.
- Avoid double-counting corporate cash, shared costs, or investments.
- Apply holdco discounts only when justified.

### Residual Income / P/B
- Prefer book value or tangible book value frameworks.
- Normalize ROE and cost of equity.
- Do not borrow EV/EBITDA-style industrial methods for banks and insurers.

## 10. Official-source search patterns

Use focused search queries such as:

- `<company> investor relations`
- `<ticker> annual report site:sec.gov`
- `<ticker> 10-K site:sec.gov`
- `<ticker> 10-Q site:sec.gov`
- `<company> earnings release investor relations`
- `<company> investor presentation pdf`

For ADRs or non-US issuers, search the primary exchange filing portal if more relevant than SEC.

## 11. Final self-check

Before finishing, ask:

1. What is the main conclusion?
2. Which Tier 1 evidence most strongly supports it?
3. Which numbers are current, and which are only historical context?
4. Is any material claim supported only by Tier 3?
5. Does the chosen valuation model actually match the company type?
6. If the user challenges one claim, can you point to the source quickly?

If any answer is weak, tighten the report before sending it.
