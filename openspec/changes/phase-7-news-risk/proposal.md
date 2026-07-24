# Phase 7: News Correlation & Risk (新闻关联与风险提示)

## Why

Phases 1-6 provide comprehensive financial data and analysis. Phase 7 adds external context: linking portfolio holdings to relevant news for risk/opportunity briefings.

The user needs to know: "Is anything in the news affecting my finances?" — without manually scanning news sources.

## What Changes

- **Keyword Mapping**: Portfolio → search keywords (stock codes, sectors, regions, property areas)
- **News Retrieval**: Search for relevant news articles
- **Relevance Scoring**: Filter noise, only surface high-relevance items
- **Risk/Opportunity Briefing**: Daily/weekly summary of relevant news
- **Privacy**: Only de-identified keywords sent to news APIs

## Capabilities

### New Capabilities
- `keyword-mapper` — Portfolio to search keyword generation
- `news-retrieval` — News article fetching
- `relevance-scorer` — Noise filtering and scoring
- `risk-briefing` — News-to-holding correlation report

## Impact

- **Code**: News client, keyword mapper, relevance scorer, briefing generator
- **Config**: Keyword mappings in accounts.yaml
- **Tests**: Unit tests for each component; integration test
- **Dependencies**: News API client (configurable, no hard dependency on specific provider)
