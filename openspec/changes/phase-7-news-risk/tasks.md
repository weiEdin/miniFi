# Phase 7: News Correlation & Risk Tasks

## 1. Keyword Mapper

- [x] 1.1 Create src/core/news/keyword_mapper.py
- [x] 1.2 Implement portfolio to keyword mapping
- [x] 1.3 Create tests/unit/test_keyword_mapper.py
- [x] 1.4 Run tests and verify 2 tests pass

## 2. News Retrieval

- [x] 2.1 Create src/core/news/retriever.py with abstract client
- [x] 2.2 Implement mock/skeleton for testing
- [x] 2.3 Create tests/unit/test_news_retrieval.py
- [x] 2.4 Run tests and verify 1 test passes

## 3. Relevance Scorer

- [x] 3.1 Create src/core/news/scorer.py
- [x] 3.2 Implement scoring and filtering logic
- [x] 3.3 Create tests/unit/test_relevance_scorer.py
- [x] 3.4 Run tests and verify 2 tests pass

## 4. Briefing Generator

- [x] 4.1 Create src/core/news/briefing.py
- [x] 4.2 Implement markdown briefing generation
- [x] 4.3 Create tests/unit/test_briefing_generator.py
- [x] 4.4 Run tests and verify 1 test passes

## 5. News CLI Commands

- [x] 5.1 Create src/cli/news.py with news commands
- [x] 5.2 Implement minifi news --keywords-only
- [x] 5.3 Implement minifi news --briefing
- [x] 5.4 Register commands in main.py
- [x] 5.5 Create tests/unit/test_news_cli.py
- [x] 5.6 Run tests and verify 2 tests pass

## 6. Integration Test

- [x] 6.1 Create tests/integration/test_news_pipeline.py
- [x] 6.2 Test full flow: holdings → keywords → relevance → briefing
- [x] 6.3 Run test and verify 1 test passes

## 7. Final Verification

- [x] 7.1 Run all unit tests
- [x] 7.2 Run integration tests
- [x] 7.3 Run ruff check
- [x] 7.4 Verify all tests pass
