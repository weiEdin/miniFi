from dataclasses import dataclass


@dataclass
class ScoredArticle:
    article: object  # Article from retriever
    score: float  # 0.0 to 1.0
    category: str  # "risk" | "opportunity" | "neutral"
    related_holdings: list  # list of holding names/descriptions


class RelevanceScorer:
    def score(self, articles: list, holdings: list, keywords: list[str]) -> list[ScoredArticle]:
        """Score and filter articles by relevance.

        Scoring criteria:
        - Keyword overlap with portfolio keywords
        - Recency (more recent = higher score)
        - Source credibility (placeholder)

        Returns articles sorted by score (highest first).
        """
        scored = []
        for article in articles:
            score = self._calculate_score(article, keywords)
            if score > 0.3:  # threshold
                category = self._classify(article)
                related = self._find_related(article, holdings)
                scored.append(ScoredArticle(
                    article=article,
                    score=score,
                    category=category,
                    related_holdings=related,
                ))
        return sorted(scored, key=lambda x: x.score, reverse=True)

    def _calculate_score(self, article, keywords) -> float:
        """Calculate relevance score based on keyword overlap."""
        text = f"{article.title} {article.summary}".lower()
        matches = sum(1 for kw in keywords if kw.lower() in text)
        return min(matches / max(len(keywords), 1), 1.0)

    def _classify(self, article) -> str:
        """Classify as risk, opportunity, or neutral."""
        text = f"{article.title} {article.summary}".lower()
        risk_words = ["risk", "drop", "fall", "decline", "loss", "crisis"]
        opp_words = ["rise", "gain", "growth", "opportunity", "profit"]
        risk_score = sum(1 for w in risk_words if w in text)
        opp_score = sum(1 for w in opp_words if w in text)
        if risk_score > opp_score:
            return "risk"
        if opp_score > risk_score:
            return "opportunity"
        return "neutral"

    def _find_related(self, article, holdings) -> list:
        """Find holdings related to this article."""
        return []  # Placeholder
