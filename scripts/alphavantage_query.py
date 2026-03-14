#!/usr/bin/env python3
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_URL = "https://www.alphavantage.co/query"
DEFAULT_TIMEOUT = 30
MCPOORTER_PATH = Path("/root/.openclaw/workspace/config/mcporter.json")


def load_api_key() -> str:
    env_key = os.getenv("ALPHAVANTAGE_API_KEY", "").strip()
    if env_key:
        return env_key

    if MCPOORTER_PATH.exists():
        try:
            data = json.loads(MCPOORTER_PATH.read_text(encoding="utf-8"))
            base_url = (
                data.get("mcpServers", {})
                .get("alphavantage", {})
                .get("baseUrl", "")
                .strip()
            )
            if base_url:
                parsed = urllib.parse.urlparse(base_url)
                query = urllib.parse.parse_qs(parsed.query)
                api_key = (query.get("apikey") or [""])[0].strip()
                if api_key:
                    return api_key
        except Exception as exc:  # pragma: no cover - defensive path
            raise SystemExit(f"Failed to parse Alpha Vantage config: {exc}")

    raise SystemExit(
        "Missing Alpha Vantage API key. Set ALPHAVANTAGE_API_KEY or configure /root/.openclaw/workspace/config/mcporter.json"
    )


def parse_params(items: list[str]) -> dict[str, str]:
    params: dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise SystemExit(f"Expected KEY=VALUE parameter, got: {item}")
        key, value = item.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise SystemExit(f"Invalid parameter key in: {item}")
        params[key] = value
    return params


def request(function: str, params: dict[str, str], timeout: int) -> tuple[str, str]:
    query_params = {"function": function.upper(), "apikey": load_api_key(), **params}
    url = f"{BASE_URL}?{urllib.parse.urlencode(query_params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "OpenClaw Tiered Equity Research/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        content_type = resp.headers.get_content_type() or "application/octet-stream"
        body = resp.read().decode("utf-8", errors="replace")
    return body, content_type


def maybe_trim_json(data: Any, limit_feed: int | None) -> Any:
    if not limit_feed or not isinstance(data, dict):
        return data

    trimmed = dict(data)
    for key in ["feed", "bestMatches", "data", "top_gainers", "top_losers", "most_actively_traded", "holdings", "transactions"]:
        value = trimmed.get(key)
        if isinstance(value, list):
            trimmed[key] = value[:limit_feed]
    return trimmed


def print_json(data: Any, pretty: bool) -> None:
    if pretty:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main() -> int:
    parser = argparse.ArgumentParser(description="Alpha Vantage helper for tiered-equity-research")
    parser.add_argument("function", help="Alpha Vantage function name, e.g. OVERVIEW or NEWS_SENTIMENT")
    parser.add_argument("params", nargs="*", metavar="KEY=VALUE", help="query parameters in KEY=VALUE form")
    parser.add_argument("--datatype", choices=["json", "csv"], default="json", help="response datatype")
    parser.add_argument("--limit-feed", type=int, default=None, help="trim common list fields in JSON output")
    parser.add_argument("--no-pretty", action="store_true", help="print compact JSON")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="request timeout in seconds")
    args = parser.parse_args()

    params = parse_params(args.params)
    params.setdefault("datatype", args.datatype)

    body, content_type = request(args.function, params, args.timeout)

    if args.datatype == "csv" or content_type == "text/csv":
        print(body.strip())
        return 0

    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        print(body.strip())
        return 0

    if isinstance(data, dict) and any(k in data for k in ["Error Message", "Note", "Information"]):
        print_json(data, pretty=not args.no_pretty)
        return 1

    data = maybe_trim_json(data, args.limit_feed)
    print_json(data, pretty=not args.no_pretty)
    return 0


if __name__ == "__main__":
    sys.exit(main())
