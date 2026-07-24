from dataclasses import dataclass


@dataclass
class Article:
    title: str
    summary: str
    date: str
    source: str
    url: str = ""


class NewsRetriever:
    def search(self, keywords: list[str], days: int = 7) -> list[Article]:
        """Search for news articles matching keywords.

        Phase 7: Returns empty list (no API configured yet).
        Future: Will query configured news API.
        """
        return []
