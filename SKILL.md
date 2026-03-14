---
name: tiered-equity-research
description: Produce detailed public-company and stock research reports with a strict source hierarchy, freshness checks, explicit valuation-model selection, and target-price discipline. Use when asked to analyze a listed company or ticker, explain an earnings/company/industry event, write a full equity research report or investment memo, compare peers, estimate a reasonable target price, or judge whether a stock-related claim is credible. Prioritize official company websites, investor-relations pages, SEC or exchange filings; use Finnhub and Alpha Vantage as secondary structured-data sources; use StockAnalysis-like finance sites and web search only for corroboration and peer context.
---

# Tiered Equity Research

Use this skill to write serious equity research with explicit source discipline and model-matched valuation.

## Workflow

0. Run the Finnhub setup gate for fresh installs.
   - On the first invocation after install, or whenever Finnhub setup status is unknown, ask the user to configure Finnhub API before continuing.
   - Read `references/data-source-setup.md` for the exact setup wording and supported configuration paths.
   - Only skip this clarification if the user has already confirmed configuration, or Finnhub has already been successfully used in the current conversation/session.

1. Resolve the company, ticker, market, event scope, and output depth.
   - If the user gives only a company name, resolve the ticker before writing.
   - If the user gives only a ticker, shorthand, or a potentially ambiguous name, confirm the intended company before drafting. For example, when the user asks for `NVDA 研报`, first confirm that the target is `NVIDIA` and then ask whether they want a `简版` or `详细版 / 完整研报`, unless the user has already made both points clear.
   - If the user gives an event, define whether it is an earnings event, company-specific event, industry change, or valuation update.
   - If the user does not specify report depth, ask once whether they want a brief note or a detailed full report when that choice would materially change the work product.

2. Read the required core skeleton in `references/report-template.md` before drafting a full report.
   - Treat it as a minimum coverage checklist, not a rigid essay outline.
   - If the user asks for `完整研报`, or the company is complex enough to benefit from a fuller sell-side structure, also read `references/report-structure-guidance.md` and use the expanded shape selectively.

3. If the user wants a rating, target price, or explicit valuation call, read `references/valuation-framework.md` before drafting the valuation section.

4. Build the evidence stack in order.
   - **Tier 1:** official company website, investor-relations page, earnings release, annual/quarterly report, presentation, SEC filing, exchange filing.
   - **Tier 2:** Finnhub and Alpha Vantage structured data.
   - **Tier 3:** StockAnalysis-like finance sites and general web search.

5. Apply credibility and freshness filters before writing.
   - Read `references/research-standards.md` for the full rules.
   - Do not let a lower-tier source set a core fact when a higher-tier source exists.
   - Do not include a material event unless it comes from a high-credibility source.
   - Do not present stale data as current; carry the period or as-of date with every important number.

6. Pull data with the lightest reliable tool mix.
   - Use official sources first for business description, guidance, filings, risk factors, major events, and management commentary.
   - Use Finnhub for quote/profile/news/earnings snapshot work.
   - Use Alpha Vantage for low-frequency time series, company overview, statements, earnings, transcript, and sentiment support.
   - Read `references/local-data-recipes.md` when you need command examples or local paths.

7. Choose the valuation frame in this order when a target price is needed.
   - **Bank / insurance:** primary `Residual Income` or `P/B`.
   - **Multi-business with good segment disclosure:** primary `SOTP`, secondary `group-level comps`.
   - **High-growth with unstable margins and EV/Revenue as the market convention:** primary `Reverse DCF`, secondary `EV/Revenue comps`.
   - **Profitable, cash-flow-stable, non-financial / non-resource / non-real-estate companies with visible medium-term growth:** primary `DCF`, secondary `trading comps`.
   - If none fits cleanly, use sector-standard trading comps only as context and feel free to write `暂不设目标价`.

8. Use `scripts/valuation_models.py` when the report needs explicit arithmetic for DCF, reverse DCF, comps, SOTP roll-up, or residual-income work.

9. Draft the report in Chinese by default.
   - Lead with the conclusion, then the evidence.
   - Keep facts and judgment clearly separated.
   - Prefer professional research syntax in summaries, section wrap-ups, and final judgments; avoid overly口语化 or slogan-like phrasing unless the user explicitly wants a conversational tone.
   - If support is insufficient, write `暂不评级`, `暂不设目标价`, `未核实`, or `暂无可靠数据` instead of filling gaps.

10. Finish with a source audit.
    - Confirm every material claim can be traced to a source.
    - Confirm the report includes an explicit source section grouped by tier.
    - If important data is missing, say so directly in the report.

## Hard rules

- Prefer Tier 1 over every other tier.
- Use Tier 2 to accelerate structured retrieval, not to overrule official filings.
- Use Tier 3 only for corroboration, screening, and peer/valuation context.
- Exclude rumors, forums, social posts, and unattributed claims from the thesis.
- Exclude events from the core thesis unless they are still relevant as of the report date.
- Give a target price only when the valuation section shows the chosen model, its time basis, its key assumptions, and why that model fits the company type.
- Let the primary model anchor the target-price call; use the secondary model as a cross-check, not as decoration.
- Do not blindly average two wildly different model outputs. Explain the gap or keep `暂不设目标价`.
- Do not use bank/insurance valuation shortcuts borrowed from industrial companies.
- Do not force every report into identical section headings. Keep the required evidence, valuation discipline, and source audit, but adapt section depth, ordering, and emphasis to the company type, catalyst, and user request.
- When the target company, requested report depth, or Finnhub setup status is not fully clear from the user’s wording, clarify first before collecting data or drafting. One concise clarification is enough.
- Use professional summary language in key takeaway and final-view sections; prefer formulations like `结论：...`, `投资判断：...`, or `最终判断：...` over punchy but imprecise slogans.
- If data conflicts across sources, state the conflict and adopt the highest-tier source.

## Minimum evidence checklist

Before finalizing a full report, make sure you have at least:

1. One official company or filing source.
2. One current-price source with a clear as-of time/date.
3. One recent earnings, guidance, or filing source.
4. One valuation or peer-context source.
5. A dated source list grouped by Tier 1 / Tier 2 / Tier 3.
6. Enough verified inputs to support the chosen valuation model; otherwise write `暂不设目标价`.
