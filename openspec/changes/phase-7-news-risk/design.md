# Technical Design: Phase 7 — News Correlation & Risk

## Key Components

### 1. Keyword Mapper (`src/core/news/keyword_mapper.py`)

```python
class KeywordMapper:
    def map_portfolio(self, holdings: list) -> list[str]:
        """Generate search keywords from holdings."""
        # De-identify: use sector/region, not specific amounts
        # e.g., "UK property", "GBP interest rates", "China economy"
        keywords = set()
        for h in holdings:
            keywords.update(h.search_keywords)
        return list(keywords)
```

### 2. News Retrieval (`src/core/news/retriever.py`)

```python
class NewsRetriever:
    def search(self, keywords: list[str], days: int = 7) -> list[Article]:
        """Search for news articles matching keywords."""
        # Abstract client — user configures provider
        # Returns articles with title, summary, date, source
```

### 3. Relevance Scorer (`src/core/news/scorer.py`)

```python
class RelevanceScorer:
    def score(self, articles: list[Article], holdings: list) -> list[ScoredArticle]:
        """Score and filter articles by relevance."""
        # Keyword overlap, sector match, recency
        # Filter out low-relevance noise
```

### 4. Risk Briefing Generator (`src/core/news/briefing.py`)

```python
class RiskBriefing:
    def generate(self, scored_articles: list, date: str) -> str:
        """Generate markdown risk/opportunity briefing."""
        # Group by holding/sector
        # Classify as risk or opportunity
        # Output structured briefing
```

### 5. CLI Commands

```bash
minifi news --keywords-only
# Show what keywords would be searched (privacy check)

minifi news --briefing
# Generate risk briefing

minifi news --briefing --output briefing.md
# Save briefing to file
```

## Privacy Design

- Keywords are de-identified: no specific amounts, account numbers, or personal identifiers
- Only sector/region/theme keywords sent to external API
- User can review keywords before first search

## Tests

- `test_keyword_mapper.py` — Portfolio to keywords
- `test_relevance_scorer.py` — Scoring and filtering
- `test_briefing_generator.py` — Briefing output
- `test_news_cli.py` — CLI commands
- `test_news_pipeline.py` — Integration test

## Dependencies

Optional: news API client library (configurable per user)
