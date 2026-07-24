# Phase 7 Task 3: Relevance Scorer — Report

**Status:** DONE  
**Commit:** `1aa7270` — `feat: add RelevanceScorer for Phase 7 news correlation`

## Files Created

- `src/core/news/scorer.py` — `ScoredArticle` dataclass + `RelevanceScorer` class
- `tests/unit/test_relevance_scorer.py` — 4 unit tests

## Implementation

- **ScoredArticle**: dataclass with `article`, `score` (0.0–1.0), `category` (risk/opportunity/neutral), `related_holdings`
- **RelevanceScorer.score()**: scores articles by keyword overlap, filters below 0.3 threshold, sorts descending
- **_classify()**: counts risk vs opportunity keywords in title+summary
- **_find_related()**: placeholder returning empty list

## Test Summary

| Test | Status |
|------|--------|
| `test_score_articles_with_keyword_matches` | PASS |
| `test_filter_low_relevance_articles` | PASS |
| `test_classify_risk_vs_opportunity` | PASS |
| `test_sorted_by_score_descending` | PASS |

- **Relevance scorer tests:** 4/4 passed
- **Full suite:** 183/183 passed
- **Ruff:** All checks passed
