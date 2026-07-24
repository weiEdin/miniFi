from src.core.news.briefing import RiskBriefing
from src.core.news.retriever import Article
from src.core.news.scorer import ScoredArticle


class TestRiskBriefing:
    def test_generate_briefing_with_articles(self):
        articles = [
            ScoredArticle(
                article=Article(
                    title="Housing market decline",
                    summary="UK property prices are expected to drop significantly.",
                    date="2026-07-10",
                    source="Reuters",
                ),
                score=0.85,
                category="risk",
                related_holdings=["Residential REIT"],
            ),
            ScoredArticle(
                article=Article(
                    title="Tech sector gains",
                    summary="Major tech companies report strong quarterly profits.",
                    date="2026-07-10",
                    source="Bloomberg",
                ),
                score=0.72,
                category="opportunity",
                related_holdings=["Tech ETF"],
            ),
        ]
        briefing = RiskBriefing()
        result = briefing.generate(articles, date="2026-07-10")

        assert "# News Briefing — 2026-07-10" in result
        assert "## Risks" in result
        assert "## Opportunities" in result
        assert "Housing market decline" in result
        assert "Tech sector gains" in result
        assert "score: 0.85" in result
        assert "score: 0.72" in result
        assert "## Summary" in result
        assert "1 risks, 1 opportunities identified." in result

    def test_generate_briefing_no_articles(self):
        briefing = RiskBriefing()
        result = briefing.generate([])

        assert result == "# News Briefing — today\n\nNo relevant news found."

    def test_generate_briefing_only_risks(self):
        articles = [
            ScoredArticle(
                article=Article(
                    title="Market crash imminent",
                    summary="Analysts predict a sharp downturn.",
                    date="2026-07-10",
                    source="Reuters",
                ),
                score=0.95,
                category="risk",
                related_holdings=["S&P 500"],
            ),
        ]
        briefing = RiskBriefing()
        result = briefing.generate(articles)

        assert "## Risks" in result
        assert "## Opportunities" not in result
        assert "1 risks, 0 opportunities identified." in result

    def test_generate_briefing_only_opportunities(self):
        articles = [
            ScoredArticle(
                article=Article(
                    title="Solar energy boom",
                    summary="Renewable energy sector sees record investments.",
                    date="2026-07-10",
                    source="Bloomberg",
                ),
                score=0.88,
                category="opportunity",
                related_holdings=["Clean Energy Fund"],
            ),
        ]
        briefing = RiskBriefing()
        result = briefing.generate(articles)

        assert "## Risks" not in result
        assert "## Opportunities" in result
        assert "0 risks, 1 opportunities identified." in result

    def test_generate_briefing_default_date(self):
        briefing = RiskBriefing()
        result = briefing.generate([])

        assert "today" in result
