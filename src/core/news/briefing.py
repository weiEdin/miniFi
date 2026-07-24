class RiskBriefing:
    def generate(self, scored_articles: list, date: str = None) -> str:
        if not scored_articles:
            return f"{self._header(date or 'today')}\n\nNo relevant news found."

        risks = [a for a in scored_articles if a.category == "risk"]
        opportunities = [a for a in scored_articles if a.category == "opportunity"]

        sections = [self._header(date or "today")]

        if risks:
            sections.append(self._section("Risks", risks))
        if opportunities:
            sections.append(self._section("Opportunities", opportunities))

        sections.append(self._summary(len(risks), len(opportunities)))

        return "\n\n".join(sections)

    def _header(self, date: str) -> str:
        return f"# News Briefing — {date}"

    def _section(self, title: str, articles: list) -> str:
        lines = [f"## {title}"]
        for a in articles:
            article = a.article
            lines.append(f"- **{article.title}** (score: {a.score:.2f})")
            lines.append(f"  {article.summary[:100]}...")
        return "\n".join(lines)

    def _summary(self, risk_count: int, opp_count: int) -> str:
        return f"## Summary\n\n{risk_count} risks, {opp_count} opportunities identified."
