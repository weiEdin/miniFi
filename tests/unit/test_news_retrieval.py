from src.core.news.retriever import Article, NewsRetriever


class TestNewsRetriever:
    def test_search_returns_empty_list(self):
        retriever = NewsRetriever()
        results = retriever.search(["UK property", "GBP exchange rate"])
        assert results == []
        assert isinstance(results, list)
