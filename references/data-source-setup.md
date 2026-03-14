# Data Source Setup

Use this file when the skill is called in a fresh install, when Finnhub readiness is unknown, or when Finnhub calls fail because the API key is missing.

## Required first-use behavior

Before relying on Finnhub-backed Tier 2 data in a fresh setup, ask the user one concise setup question first.

Recommended wording:

`先确认一下，Finnhub API 是否已经配置好？如果还没有，请先配置后我再继续做研报。你可以选择简版或详细版，我这边会在配置完成后继续。`

If the user asked for a specific ticker such as `NVDA`, you may combine both clarifications into one sentence:

`先确认一下，你说的 NVDA 是否指 NVIDIA？另外 Finnhub API 是否已经配置好；如果没配，我需要你先配置一下。你这次要简版还是详细版？`

## Supported Finnhub configuration paths

The bundled Finnhub script reads the API key from either:

1. environment variable: `FINNHUB_API_KEY`
2. file: `/root/.openclaw/workspace/skills/finnhub-stock/scripts/api_key.txt`

The file should contain the raw API key only, with no extra text.

## What to say if the key is missing

Use concise wording such as:

`当前环境还没检测到 Finnhub API key。请先设置 FINNHUB_API_KEY，或把 key 写入 /root/.openclaw/workspace/skills/finnhub-stock/scripts/api_key.txt，然后我继续。`

## When to stop asking

Do not keep repeating the setup question if either condition is met:
- the user has already confirmed Finnhub is configured in the current conversation/session
- a Finnhub command has already succeeded in the current conversation/session

## If the user cannot configure now

Default behavior: pause and wait.

Only proceed without Finnhub if the user explicitly asks you to continue in degraded mode. If that happens:
- rely more heavily on Tier 1 official sources
- use Alpha Vantage and other allowed sources only as available
- explicitly disclose in the report that Finnhub-backed Tier 2 coverage was unavailable in this run
