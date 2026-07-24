# Phase 7 Task 5: News CLI Commands — Report

## Status: DONE

## Commits
- `9eca0e2` feat: add news CLI commands (--keywords-only, --briefing)

## Test Summary
- `test_keywords_only_shows_keywords`: PASSED
- `test_briefing_generates_output`: PASSED
- Full suite: 190 passed

## What Was Built

### `src/cli/news.py`
Two CLI modes via `minifi news`:
- `--keywords-only`: Loads holdings from DB, maps to search keywords via `KeywordMapper`, prints keyword list
- `--briefing`: Runs full pipeline (KeywordMapper → NewsRetriever → RelevanceScorer → RiskBriefing), outputs markdown briefing

### `src/cli/main.py`
Registered `news` command on the CLI group.

### `tests/unit/test_news_cli.py`
Two tests seeding a UK property holding and verifying:
- Keywords output includes expected terms
- Briefing output contains the header
