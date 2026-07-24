from src.core.news.retriever import Article
from src.core.news.scorer import RelevanceScorer


class TestRelevanceScorer:
    def test_score_articles_with_keyword_matches(self):
        scorer = RelevanceScorer()
        articles = [
            Article(title="UK property market rises", summary="Growth in London housing", date="2026-07-10", source="Reuters"),
            Article(title="Tech stocks decline", summary="Losses in NASDAQ", date="2026-07-09", source="BBC"),
            Article(title="Weather update", summary="Sunny today", date="2026-07-10", source="Met Office"),
        ]
        keywords = ["UK", "property"]
        scored = scorer.score(articles, holdings=[], keywords=keywords)

        assert len(scored) == 1
        assert scored[0].article is articles[0]
        assert scored[0].score > 0.0
        assert scored[0].category == "opportunity"

    def test_filter_low_relevance_articles(self):
        scorer = RelevanceScorer()
        articles = [
            Article(title="UK property market rises", summary="Growth in London housing", date="2026-07-10", source="Reuters"),
            Article(title="Cooking tips", summary="How to bake bread at home", date="2026-07-09", source="Food Network"),
        ]
        keywords = ["UK", "property"]
        scored = scorer.score(articles, holdings=[], keywords=keywords)

        assert len(scored) == 1
        assert scored[0].article is articles[0]

    def test_classify_risk_vs_opportunity(self):
        scorer = RelevanceScorer()
        risk_article = Article(title="Property risk rises", summary="Decline expected", date="2026-07-10", source="Reuters")
        opp_article = Article(title="Housing gain", summary="Rise in profits", date="2026-07-10", source="BBC")
        neutral_article = Article(title="UK market update", summary="Stable today", date="2026-07-10", source="BBC")

        assert scorer._classify(risk_article) == "risk"
        assert scorer._classify(opp_article) == "opportunity"
        assert scorer._classify(neutral_article) == "neutral"

    def test_sorted_by_score_descending(self):
        scorer = RelevanceScorer()
        articles = [
            Article(title="UK", summary="property", date="2026-07-10", source="Reuters"),
            Article(title="UK property", summary="market update", date="2026-07-10", source="BBC"),
        ]
        keywords = ["UK", "property"]
        scored = scorer.score(articles, holdings=[], keywords=keywords)

        assert len(scored) == 2
        assert scored[0].score >= scored[1].score
