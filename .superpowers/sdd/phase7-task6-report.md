# Phase 7 Task 6: News Pipeline Integration Test

## Status: DONE

## Commit
- `a728e33` test: add Phase 7 news pipeline integration tests

## Test Summary
- 3 new tests created in `tests/integration/test_news_pipeline.py`
- `test_full_news_pipeline`: Seeds DB → maps portfolio to keywords → searches news (empty) → scores (empty) → generates "no news" briefing → verifies all outputs
- `test_scorer_classifies_articles`: Verifies RelevanceScorer correctly classifies risk/opportunity/neutral articles
- `test_briefing_with_articles`: Verifies briefing generation with scored articles includes date, sections, and summary
- Full suite: **193 passed** (0 failures)
