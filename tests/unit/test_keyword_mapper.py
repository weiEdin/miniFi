from src.core.news.keyword_mapper import KeywordMapper


def test_map_portfolio_to_keywords():
    mapper = KeywordMapper()
    holdings = [
        {"name": "Flat in London", "asset_type": "property", "currency": "GBP", "domain": "UK_INVESTMENTS"},
        {"name": "HK Stock", "asset_type": "equity", "currency": "HKD", "domain": "HK_INVESTMENTS"},
    ]
    keywords = mapper.map_portfolio(holdings)
    assert "UK property market" in keywords
    assert "UK rental market" in keywords
    assert "GBP exchange rate" in keywords
    assert "UK economy" in keywords
    assert "UK investment market" in keywords
    assert len(keywords) == 5


def test_empty_portfolio_returns_empty_list():
    mapper = KeywordMapper()
    assert mapper.map_portfolio([]) == []