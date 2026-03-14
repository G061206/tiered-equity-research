#!/usr/bin/env python3
import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


def parse_float_list(value: str) -> list[float]:
    items = [item.strip() for item in value.split(",") if item.strip()]
    if not items:
        raise SystemExit("Expected at least one comma-separated numeric value")
    try:
        return [float(item) for item in items]
    except ValueError as exc:  # pragma: no cover - defensive path
        raise SystemExit(f"Failed to parse float list: {exc}")


def parse_optional_float_list(value: str | None) -> list[float] | None:
    if value is None:
        return None
    return parse_float_list(value)


def discount(value: float, rate: float, year: int) -> float:
    return value / ((1.0 + rate) ** year)


def ensure_rate_spread(discount_rate: float, terminal_growth: float, label: str) -> None:
    if discount_rate <= terminal_growth:
        raise SystemExit(f"{label} must be greater than terminal growth")


def print_json(data: Any, pretty: bool) -> None:
    if pretty:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def dcf(args: argparse.Namespace) -> dict[str, Any]:
    ensure_rate_spread(args.wacc, args.terminal_growth, "WACC")
    growths = parse_float_list(args.growth)

    fcff = args.fcff0
    rows: list[dict[str, Any]] = []
    explicit_pv = 0.0
    for year, growth in enumerate(growths, start=1):
        fcff = fcff * (1.0 + growth)
        pv = discount(fcff, args.wacc, year)
        explicit_pv += pv
        rows.append(
            {
                "year": year,
                "growth": growth,
                "fcff": fcff,
                "pv_fcff": pv,
            }
        )

    terminal_fcff = fcff * (1.0 + args.terminal_growth)
    terminal_value = terminal_fcff / (args.wacc - args.terminal_growth)
    pv_terminal_value = discount(terminal_value, args.wacc, len(growths))
    enterprise_value = explicit_pv + pv_terminal_value
    equity_value = (
        enterprise_value
        - args.net_debt
        - args.minority_interest
        + args.non_operating_assets
    )
    price_per_share = equity_value / args.shares

    return {
        "model": "dcf",
        "inputs": {
            "fcff0": args.fcff0,
            "growth": growths,
            "wacc": args.wacc,
            "terminal_growth": args.terminal_growth,
            "net_debt": args.net_debt,
            "minority_interest": args.minority_interest,
            "non_operating_assets": args.non_operating_assets,
            "shares": args.shares,
        },
        "forecast": rows,
        "terminal": {
            "terminal_fcff": terminal_fcff,
            "terminal_value": terminal_value,
            "pv_terminal_value": pv_terminal_value,
        },
        "summary": {
            "explicit_pv": explicit_pv,
            "enterprise_value": enterprise_value,
            "equity_value": equity_value,
            "price_per_share": price_per_share,
        },
    }


def reverse_dcf_enterprise_value(
    target_ev: float,
    revenue0: float,
    years: int,
    margin_start: float,
    margin_target: float,
    tax_rate: float,
    sales_to_capital: float,
    wacc: float,
    terminal_growth: float,
    terminal_margin: float | None,
) -> tuple[float, list[dict[str, Any]], float]:
    ensure_rate_spread(wacc, terminal_growth, "WACC")
    if sales_to_capital <= 0:
        raise SystemExit("sales-to-capital must be positive")
    if years < 1:
        raise SystemExit("years must be at least 1")
    if revenue0 <= 0:
        raise SystemExit("revenue0 must be positive")

    terminal_margin_value = terminal_margin if terminal_margin is not None else margin_target

    def project(cagr: float) -> tuple[float, list[dict[str, Any]], float]:
        revenue = revenue0
        rows: list[dict[str, Any]] = []
        total_pv = 0.0
        for year in range(1, years + 1):
            next_revenue = revenue * (1.0 + cagr)
            margin = margin_start + (margin_target - margin_start) * (year / years)
            ebit = next_revenue * margin
            after_tax_ebit = ebit * (1.0 - tax_rate)
            reinvestment = max(next_revenue - revenue, 0.0) / sales_to_capital
            fcff = after_tax_ebit - reinvestment
            pv_fcff = discount(fcff, wacc, year)
            total_pv += pv_fcff
            rows.append(
                {
                    "year": year,
                    "revenue": next_revenue,
                    "operating_margin": margin,
                    "ebit": ebit,
                    "after_tax_ebit": after_tax_ebit,
                    "reinvestment": reinvestment,
                    "fcff": fcff,
                    "pv_fcff": pv_fcff,
                }
            )
            revenue = next_revenue

        revenue_next = revenue * (1.0 + terminal_growth)
        ebit_next = revenue_next * terminal_margin_value
        after_tax_ebit_next = ebit_next * (1.0 - tax_rate)
        terminal_reinvestment = max(revenue_next - revenue, 0.0) / sales_to_capital
        terminal_fcff = after_tax_ebit_next - terminal_reinvestment
        terminal_value = terminal_fcff / (wacc - terminal_growth)
        pv_terminal_value = discount(terminal_value, wacc, years)
        total_pv += pv_terminal_value
        return total_pv, rows, pv_terminal_value

    low = -0.80
    high = 0.30
    low_value, _, _ = project(low)
    high_value, _, _ = project(high)

    while high_value < target_ev and high < 10.0:
        high *= 1.5
        if high <= -0.99:
            high = -0.5
        high_value, _, _ = project(high)

    while low_value > target_ev and low > -0.99:
        low = (low - 1.0) / 2.0
        if low <= -0.99:
            low = -0.99
        low_value, _, _ = project(low)
        if low == -0.99:
            break

    if not (low_value <= target_ev <= high_value):
        raise SystemExit(
            "Could not bracket an implied CAGR for the provided inputs; check target EV, margins, discount rate, or sales-to-capital"
        )

    implied_cagr = 0.0
    forecast: list[dict[str, Any]] = []
    pv_terminal_value = 0.0
    for _ in range(120):
        implied_cagr = (low + high) / 2.0
        value, rows, pv_tv = project(implied_cagr)
        forecast = rows
        pv_terminal_value = pv_tv
        if abs(value - target_ev) < max(1e-6, abs(target_ev) * 1e-8):
            break
        if value < target_ev:
            low = implied_cagr
        else:
            high = implied_cagr

    return implied_cagr, forecast, pv_terminal_value


def reverse_dcf(args: argparse.Namespace) -> dict[str, Any]:
    target_equity = None
    if args.price is not None:
        target_equity = args.price * args.shares
        target_ev = (
            target_equity
            + args.net_debt
            + args.minority_interest
            - args.non_operating_assets
        )
    else:
        target_ev = args.current_ev

    implied_cagr, forecast, pv_terminal_value = reverse_dcf_enterprise_value(
        target_ev=target_ev,
        revenue0=args.revenue0,
        years=args.years,
        margin_start=args.margin_start,
        margin_target=args.margin_target,
        tax_rate=args.tax_rate,
        sales_to_capital=args.sales_to_capital,
        wacc=args.wacc,
        terminal_growth=args.terminal_growth,
        terminal_margin=args.terminal_margin,
    )

    final_revenue = forecast[-1]["revenue"] if forecast else args.revenue0
    ntm_revenue = final_revenue * (1.0 + args.terminal_growth)
    implied_ev_to_ntm_revenue = target_ev / ntm_revenue if ntm_revenue else None

    return {
        "model": "reverse-dcf",
        "inputs": {
            "price": args.price,
            "current_ev": args.current_ev,
            "shares": args.shares,
            "net_debt": args.net_debt,
            "minority_interest": args.minority_interest,
            "non_operating_assets": args.non_operating_assets,
            "revenue0": args.revenue0,
            "years": args.years,
            "margin_start": args.margin_start,
            "margin_target": args.margin_target,
            "terminal_margin": args.terminal_margin,
            "tax_rate": args.tax_rate,
            "sales_to_capital": args.sales_to_capital,
            "wacc": args.wacc,
            "terminal_growth": args.terminal_growth,
        },
        "summary": {
            "target_equity_value": target_equity,
            "target_enterprise_value": target_ev,
            "implied_revenue_cagr": implied_cagr,
            "implied_ev_to_ntm_revenue": implied_ev_to_ntm_revenue,
            "pv_terminal_value": pv_terminal_value,
        },
        "forecast": forecast,
    }


def trading_comps(args: argparse.Namespace) -> dict[str, Any]:
    multiple_kind = args.multiple_kind
    metric = args.metric
    multiple = args.multiple

    result: dict[str, Any] = {
        "model": "trading-comps",
        "inputs": {
            "multiple_kind": multiple_kind,
            "metric": metric,
            "multiple": multiple,
            "metric_is_per_share": args.metric_is_per_share,
            "shares": args.shares,
            "net_debt": args.net_debt,
            "minority_interest": args.minority_interest,
            "non_operating_assets": args.non_operating_assets,
        },
        "summary": {},
    }

    if multiple_kind in {"pe", "pb"}:
        if args.metric_is_per_share:
            price_per_share = metric * multiple
            equity_value = price_per_share * args.shares if args.shares else None
        else:
            if args.shares is None:
                raise SystemExit("shares is required when metric is not per-share for pe/pb")
            equity_value = metric * multiple
            price_per_share = equity_value / args.shares
        enterprise_value = None
        if equity_value is not None:
            enterprise_value = (
                equity_value
                + args.net_debt
                + args.minority_interest
                - args.non_operating_assets
            )
        result["summary"] = {
            "equity_value": equity_value,
            "enterprise_value": enterprise_value,
            "price_per_share": price_per_share,
        }
        return result

    if multiple_kind not in {"ev-ebitda", "ev-ebit", "ev-revenue"}:
        raise SystemExit("multiple-kind must be one of: pe, pb, ev-ebitda, ev-ebit, ev-revenue")
    if args.shares is None:
        raise SystemExit("shares is required for EV-based multiples")

    enterprise_value = metric * multiple
    equity_value = (
        enterprise_value
        - args.net_debt
        - args.minority_interest
        + args.non_operating_assets
    )
    price_per_share = equity_value / args.shares
    result["summary"] = {
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "price_per_share": price_per_share,
    }
    return result


def load_json_payload(json_text: str | None, json_file: str | None) -> dict[str, Any]:
    if json_text is None and json_file is None:
        raise SystemExit("Provide --json or --json-file")
    if json_text is not None and json_file is not None:
        raise SystemExit("Provide only one of --json or --json-file")
    if json_text is not None:
        payload = json.loads(json_text)
    else:
        payload = json.loads(Path(json_file).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise SystemExit("SOTP payload must be a JSON object")
    return payload


def sotp(args: argparse.Namespace) -> dict[str, Any]:
    payload = load_json_payload(args.json, args.json_file)
    segments = payload.get("segments")
    if not isinstance(segments, list) or not segments:
        raise SystemExit("SOTP payload requires a non-empty segments array")

    gross_ev = 0.0
    gross_equity = 0.0
    rows: list[dict[str, Any]] = []
    for raw_segment in segments:
        if not isinstance(raw_segment, dict):
            raise SystemExit("Each SOTP segment must be an object")
        name = str(raw_segment.get("name") or f"segment-{len(rows) + 1}")
        basis = str(raw_segment.get("basis") or "ev").lower()
        if basis not in {"ev", "equity"}:
            raise SystemExit(f"Invalid segment basis for {name}: {basis}")

        if "value" in raw_segment:
            value = float(raw_segment["value"])
            method = str(raw_segment.get("method") or "direct")
        else:
            if "metric" not in raw_segment or "multiple" not in raw_segment:
                raise SystemExit(f"Segment {name} must provide either value or metric+multiple")
            metric = float(raw_segment["metric"])
            multiple = float(raw_segment["multiple"])
            value = metric * multiple
            method = str(raw_segment.get("method") or "multiple")

        if basis == "ev":
            gross_ev += value
        else:
            gross_equity += value
        rows.append(
            {
                "name": name,
                "basis": basis,
                "method": method,
                "value": value,
            }
        )

    corporate_cost_value = float(payload.get("corporate_cost_value", 0.0))
    net_debt = float(payload.get("net_debt", 0.0))
    minority_interest = float(payload.get("minority_interest", 0.0))
    non_operating_assets = float(payload.get("non_operating_assets", 0.0))
    holdco_discount = float(payload.get("holdco_discount", 0.0))
    shares = float(payload.get("shares", 0.0))

    if holdco_discount < 0 or holdco_discount >= 1:
        raise SystemExit("holdco_discount must be between 0 and 1")
    if shares <= 0:
        raise SystemExit("shares must be positive")

    equity_before_discount = (
        gross_ev
        - corporate_cost_value
        - net_debt
        - minority_interest
        + non_operating_assets
        + gross_equity
    )
    discount_value = max(equity_before_discount, 0.0) * holdco_discount
    equity_value = equity_before_discount - discount_value
    price_per_share = equity_value / shares

    return {
        "model": "sotp",
        "segments": rows,
        "summary": {
            "gross_ev_segments": gross_ev,
            "gross_equity_segments": gross_equity,
            "corporate_cost_value": corporate_cost_value,
            "net_debt": net_debt,
            "minority_interest": minority_interest,
            "non_operating_assets": non_operating_assets,
            "holdco_discount": holdco_discount,
            "holdco_discount_value": discount_value,
            "equity_value": equity_value,
            "shares": shares,
            "price_per_share": price_per_share,
        },
    }


def residual_income(args: argparse.Namespace) -> dict[str, Any]:
    ensure_rate_spread(args.cost_of_equity, args.terminal_growth, "Cost of equity")
    roes = parse_float_list(args.roe)
    payouts = parse_optional_float_list(args.payout)
    if payouts is None:
        payout_values = [0.0] * len(roes)
    elif len(payouts) == 1:
        payout_values = payouts * len(roes)
    elif len(payouts) == len(roes):
        payout_values = payouts
    else:
        raise SystemExit("payout must be a single value or match the number of ROE values")

    book_value_ps = args.book_value_ps
    rows: list[dict[str, Any]] = []
    pv_residual_income = 0.0

    for year, (roe, payout) in enumerate(zip(roes, payout_values), start=1):
        if payout < 0 or payout > 1:
            raise SystemExit("payout ratios must be between 0 and 1")
        earnings_ps = book_value_ps * roe
        dividends_ps = earnings_ps * payout
        residual_income_ps = book_value_ps * (roe - args.cost_of_equity)
        pv_ri = discount(residual_income_ps, args.cost_of_equity, year)
        pv_residual_income += pv_ri
        closing_book_value_ps = book_value_ps + earnings_ps - dividends_ps
        rows.append(
            {
                "year": year,
                "opening_book_value_ps": book_value_ps,
                "roe": roe,
                "payout": payout,
                "earnings_ps": earnings_ps,
                "dividends_ps": dividends_ps,
                "residual_income_ps": residual_income_ps,
                "pv_residual_income_ps": pv_ri,
                "closing_book_value_ps": closing_book_value_ps,
            }
        )
        book_value_ps = closing_book_value_ps

    next_book_value_ps = book_value_ps * (1.0 + args.terminal_growth)
    terminal_residual_income_ps = next_book_value_ps * (args.terminal_roe - args.cost_of_equity)
    terminal_value = terminal_residual_income_ps / (args.cost_of_equity - args.terminal_growth)
    pv_terminal_value = discount(terminal_value, args.cost_of_equity, len(roes))
    intrinsic_value_ps = args.book_value_ps + pv_residual_income + pv_terminal_value
    justified_pb = intrinsic_value_ps / args.book_value_ps if args.book_value_ps else None

    summary: dict[str, Any] = {
        "pv_residual_income_ps": pv_residual_income,
        "pv_terminal_value_ps": pv_terminal_value,
        "intrinsic_value_ps": intrinsic_value_ps,
        "justified_pb": justified_pb,
    }
    if args.shares is not None:
        summary["equity_value"] = intrinsic_value_ps * args.shares

    return {
        "model": "residual-income",
        "inputs": {
            "book_value_ps": args.book_value_ps,
            "roe": roes,
            "payout": payout_values,
            "cost_of_equity": args.cost_of_equity,
            "terminal_roe": args.terminal_roe,
            "terminal_growth": args.terminal_growth,
            "shares": args.shares,
        },
        "forecast": rows,
        "summary": summary,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Lightweight valuation helpers for tiered-equity-research")
    parser.add_argument("--no-pretty", action="store_true", help="print compact JSON")
    subparsers = parser.add_subparsers(dest="command", required=True)

    dcf_parser = subparsers.add_parser("dcf", help="Run a standard FCFF DCF")
    dcf_parser.add_argument("--fcff0", type=float, required=True, help="base-year FCFF")
    dcf_parser.add_argument("--growth", required=True, help="comma-separated annual FCFF growth assumptions")
    dcf_parser.add_argument("--wacc", type=float, required=True)
    dcf_parser.add_argument("--terminal-growth", type=float, required=True)
    dcf_parser.add_argument("--net-debt", type=float, default=0.0)
    dcf_parser.add_argument("--minority-interest", type=float, default=0.0)
    dcf_parser.add_argument("--non-operating-assets", type=float, default=0.0)
    dcf_parser.add_argument("--shares", type=float, required=True)
    dcf_parser.set_defaults(func=dcf)

    reverse_parser = subparsers.add_parser("reverse-dcf", help="Solve the revenue CAGR implied by a target EV or price")
    target_group = reverse_parser.add_mutually_exclusive_group(required=True)
    target_group.add_argument("--price", type=float, help="target price per share")
    target_group.add_argument("--current-ev", type=float, help="target enterprise value")
    reverse_parser.add_argument("--shares", type=float, required=True)
    reverse_parser.add_argument("--net-debt", type=float, default=0.0)
    reverse_parser.add_argument("--minority-interest", type=float, default=0.0)
    reverse_parser.add_argument("--non-operating-assets", type=float, default=0.0)
    reverse_parser.add_argument("--revenue0", type=float, required=True)
    reverse_parser.add_argument("--years", type=int, default=5)
    reverse_parser.add_argument("--margin-start", type=float, required=True)
    reverse_parser.add_argument("--margin-target", type=float, required=True)
    reverse_parser.add_argument("--terminal-margin", type=float)
    reverse_parser.add_argument("--tax-rate", type=float, required=True)
    reverse_parser.add_argument("--sales-to-capital", type=float, required=True)
    reverse_parser.add_argument("--wacc", type=float, required=True)
    reverse_parser.add_argument("--terminal-growth", type=float, required=True)
    reverse_parser.set_defaults(func=reverse_dcf)

    comps_parser = subparsers.add_parser("trading-comps", help="Translate a multiple and base metric into value")
    comps_parser.add_argument("--multiple-kind", required=True, choices=["pe", "pb", "ev-ebitda", "ev-ebit", "ev-revenue"])
    comps_parser.add_argument("--metric", type=float, required=True)
    comps_parser.add_argument("--multiple", type=float, required=True)
    comps_parser.add_argument("--metric-is-per-share", action="store_true")
    comps_parser.add_argument("--shares", type=float)
    comps_parser.add_argument("--net-debt", type=float, default=0.0)
    comps_parser.add_argument("--minority-interest", type=float, default=0.0)
    comps_parser.add_argument("--non-operating-assets", type=float, default=0.0)
    comps_parser.set_defaults(func=trading_comps)

    sotp_parser = subparsers.add_parser("sotp", help="Roll up a SOTP case from JSON")
    sotp_parser.add_argument("--json", help="inline JSON payload")
    sotp_parser.add_argument("--json-file", help="path to a JSON payload")
    sotp_parser.set_defaults(func=sotp)

    ri_parser = subparsers.add_parser("residual-income", help="Run a residual-income valuation")
    ri_parser.add_argument("--book-value-ps", type=float, required=True)
    ri_parser.add_argument("--roe", required=True, help="comma-separated ROE path")
    ri_parser.add_argument("--payout", help="single payout ratio or comma-separated path")
    ri_parser.add_argument("--cost-of-equity", type=float, required=True)
    ri_parser.add_argument("--terminal-roe", type=float, required=True)
    ri_parser.add_argument("--terminal-growth", type=float, required=True)
    ri_parser.add_argument("--shares", type=float)
    ri_parser.set_defaults(func=residual_income)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    data = args.func(args)
    print_json(data, pretty=not args.no_pretty)
    return 0


if __name__ == "__main__":
    sys.exit(main())
