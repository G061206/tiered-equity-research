# Valuation Framework

Read this file whenever the user wants a target price, a fair-value range, or a valuation-driven rating.

## Quick selection order

Apply the first archetype that fits cleanly:

1. **Bank / insurance**
   - Primary: `Residual Income` or `P/B`
   - Why: book value and normalized ROE usually explain value better than EBITDA-style methods.

2. **Multi-business / conglomerate with usable segment disclosure**
   - Primary: `SOTP`
   - Secondary: `group-level comps`
   - Why: different segments deserve different multiples or mini-models.

3. **High-growth company with unstable margins and EV/Revenue as the market language**
   - Primary: `Reverse DCF`
   - Secondary: `EV/Revenue comps`
   - Why: the key question is often what growth and margin path the market already prices in.

4. **Profitable, cash-flow-stable, non-financial / non-resource / non-real-estate company with visible medium-term growth**
   - Primary: `DCF`
   - Secondary: `trading comps`
   - Why: intrinsic cash generation is observable enough to model.

If the company fits multiple buckets, use this precedence:
- `Bank / insurance` overrides everything else.
- `SOTP` overrides plain `DCF` when segments are economically different and disclosure is good enough.
- `Reverse DCF` overrides plain `DCF` when margin volatility is high and the market mainly frames the name on EV/Revenue.

If no archetype fits well, state that directly and use sector-standard trading comps only as context. Do not force a target price.

## Target-price discipline

- Default to a **12-month target price** unless the user asks for spot fair value or another horizon.
- State the **valuation date / horizon / currency / share base**.
- State **why this model fits this company** before showing the result.
- Use the **primary model as the anchor**.
- Use the **secondary model as a sanity check**.
- Only blend models when the metric bases are consistent and the difference is explainable. If you blend, disclose the weights.
- If the primary and secondary results diverge too much and you cannot explain the gap, keep `暂不设目标价`.

## Model 1: DCF + trading comps

### When to use

Use when all or most are true:
- company is already profitable,
- free cash flow is reasonably stable or forecastable,
- business is not a bank / insurer / resource name / typical property developer,
- medium-term growth path is visible enough to forecast.

### Minimum inputs

- Base-year FCFF or operating cash generation proxy
- 3–5 year forecast path
- WACC / discount rate
- Terminal growth rate
- Net debt / excess cash / minority interest / non-operating assets
- Share count
- Peer set for a sanity-check multiple

### Core formula

- Enterprise value = present value of forecast FCFF + present value of terminal value
- Equity value = EV - net debt - minority interest + non-operating assets
- Per-share value = equity value / diluted shares

### Guardrails

- Keep `WACC > terminal growth`.
- Terminal growth must be conservative and tied to long-run nominal growth, not peak-cycle hopes.
- Do not build DCF on EPS alone; anchor it on FCFF or a clearly bridged operating cash-flow framework.
- If working-capital swings or stock comp distort cash flow, say so.
- Use trading comps to check whether the DCF output is directionally plausible, not to rubber-stamp it.

## Model 2: Reverse DCF + EV/Revenue comps

### When to use

Use when all or most are true:
- revenue growth is the main market narrative,
- margins are unstable, depressed, or still scaling,
- EV/Revenue is a common sell-side / market convention,
- the real question is what assumptions the current price implies.

### What “primary model” means here

Treat `Reverse DCF` as the core analytical frame:
- solve for the growth or margin path embedded in the current price,
- compare the implied path with company guidance, unit economics, and sector history,
- then use `EV/Revenue comps` to convert a defendable operating scenario into an explicit target-price range.

In other words: Reverse DCF tells you whether the market's expectations are too high or too low; EV/Revenue comps help translate the scenario into a clean 12-month target price.

### Minimum inputs

- Current EV or current price + share count + net debt
- Current revenue base
- Explicit forecast horizon
- Margin path assumptions
- Tax rate and reinvestment proxy
- Discount rate and terminal growth
- Peer EV/Revenue range on a matching forward period

### Guardrails

- Do not use reverse DCF without saying exactly which variable you solved for.
- Keep the implied assumption economically interpretable: revenue CAGR, long-run margin, or both.
- Cross-check the implied assumptions against official guidance or business reality.
- Do not present EV/Revenue comps without clarifying whether the multiple is NTM, CY+1, or FY+1.

## Model 3: SOTP + group-level comps

### When to use

Use when all or most are true:
- the company has multiple business lines with different economics,
- segment disclosure is good enough to estimate segment revenue / EBIT / EBITDA / book value,
- a single group multiple would clearly hide important differences.

### Minimum inputs

- Segment map
- Segment-level metrics for each major business line
- Segment-appropriate valuation method for each part
- Corporate costs / shared overhead treatment
- Net debt / minority interest / non-operating assets
- Share count
- Group-level comps for a final smell test

### Practical pattern

1. Value each segment with the method that fits that segment best.
2. Add the segment values.
3. Subtract net debt, minority interest, and capitalized corporate costs if needed.
4. Apply a holdco discount only when the structure truly justifies it.
5. Divide by share count.
6. Use group-level comps only as a top-down check.

### Guardrails

- Do not use SOTP if segment disclosure is too weak to support it.
- Avoid double-counting corporate cash or shared costs.
- Do not apply holdco discounts mechanically; justify them.

## Model 4: Residual Income / P/B

### When to use

Use for:
- banks,
- insurers,
- and other balance-sheet-driven financials where book value and ROE are the valuation anchor.

### Minimum inputs

- Current book value or tangible book value
- Normalized or forecast ROE path
- Cost of equity
- Payout / retention assumption
- Growth assumption
- Share count if you start from total equity rather than per-share book value

### Core formulas

Residual Income:
- Intrinsic value = current book value + present value of future residual income
- Residual income = beginning book value × (`ROE - cost of equity`)

P/B framing:
- P/B should be justified by normalized ROE versus cost of equity, not by peer median alone.

### Guardrails

- Avoid EV/EBITDA for banks and insurers.
- Distinguish reported book value from tangible book value when it matters.
- Normalize ROE across the cycle; do not extrapolate a one-off windfall quarter.
- Tie the multiple or residual-income assumptions back to capital strength, asset quality, and underwriting / margin quality.

## How to present the valuation section

Use this order in the report:

1. **Why this model fits the company**
2. **Primary model assumptions**
3. **Primary model output**
4. **Secondary cross-check and peer set reason**
5. **Final target-price call / range / no-price decision**
6. **Main sensitivity variables**

## When to withhold a target price

Write `暂不设目标价` when any of these are true:
- key inputs are unverified,
- the company type and model do not match cleanly,
- the peer set is poor,
- the primary model depends on heroic assumptions,
- the primary and secondary outputs conflict and the gap is not explainable.

## Lightweight calculator

Use `scripts/valuation_models.py` for explicit arithmetic when helpful:
- `dcf`
- `reverse-dcf`
- `trading-comps`
- `sotp`
- `residual-income`

Keep the narrative judgment in the report; use the script for repeatable math, not for replacing analysis.
