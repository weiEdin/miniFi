class KeywordMapper:
    def map_portfolio(self, holdings: list) -> list[str]:
        """Generate search keywords from holdings.

        De-identify: use sector/region themes, not specific amounts.
        e.g., "UK property", "GBP interest rates", "China economy"

        Args:
            holdings: list of dicts with {name, asset_type, currency, domain}

        Returns list of unique keyword strings.
        """
        keywords = set()
        for h in holdings:
            # Add asset type related keywords
            if h.get("asset_type") == "property":
                keywords.add("UK property market")
                keywords.add("UK rental market")
            if h.get("currency") == "GBP":
                keywords.add("GBP exchange rate")
                keywords.add("UK economy")
            if h.get("currency") == "CNY":
                keywords.add("China economy")
                keywords.add("CNY exchange rate")
            if h.get("domain") == "UK_INVESTMENTS":
                keywords.add("UK investment market")
        return sorted(list(keywords))
