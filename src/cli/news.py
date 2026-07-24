import click

from src.core.db import get_session

try:
    from src.core.models import Asset
except ImportError:
    # Refactored: Asset model removed. CLI will be rewritten.
    Asset = None

try:
    from src.core.news.briefing import RiskBriefing
    from src.core.news.keyword_mapper import KeywordMapper
    from src.core.news.retriever import NewsRetriever
    from src.core.news.scorer import RelevanceScorer
except ImportError:
    RiskBriefing = KeywordMapper = NewsRetriever = RelevanceScorer = None


def _load_holdings() -> list[dict]:
    if Asset is None:
        raise NotImplementedError("Removed in data-model refactor — feature needs rewrite")
    with get_session() as session:
        assets = session.query(Asset).all()
        return [
            {
                "name": a.name,
                "asset_type": a.asset_type,
                "currency": a.currency,
                "domain": a.domain,
            }
            for a in assets
        ]


@click.command("news")
@click.option("--keywords-only", "mode", flag_value="keywords", help="Show search keywords")
@click.option("--briefing", "mode", flag_value="briefing", help="Generate risk briefing")
def news(mode):
    """News analysis for portfolio risk monitoring."""
    if not mode:
        click.echo("Usage: minifi news --keywords-only | --briefing")
        raise SystemExit(1)

    holdings = _load_holdings()
    if not holdings:
        click.echo("No holdings found.")
        return

    mapper = KeywordMapper()
    keywords = mapper.map_portfolio(holdings)

    if mode == "keywords":
        click.echo("Search keywords:")
        for kw in keywords:
            click.echo(f"  - {kw}")
        return

    if mode == "briefing":
        retriever = NewsRetriever()
        scorer = RelevanceScorer()
        briefing_gen = RiskBriefing()

        articles = retriever.search(keywords)
        scored = scorer.score(articles, holdings, keywords)
        output = briefing_gen.generate(scored)
        click.echo(output)
