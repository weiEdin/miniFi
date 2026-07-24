MONTH_NAMES = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}


class MonthlyCFOReport:
    def generate(
        self,
        year: int,
        month: int,
        accounts: list,
        assets: list,
        snapshots: list,
        property_data: dict = None,
    ) -> str:
        sections = [
            self._header(year, month),
            self._net_worth_summary(snapshots),
            self._domain_breakdown(assets, snapshots),
            self._china_living_status(assets, snapshots),
            self._uk_operations_status(assets, snapshots),
            self._property_performance(property_data),
            self._data_quality(accounts, snapshots),
            self._action_items(),
        ]
        return "\n\n".join(s for s in sections if s)

    def _header(self, year: int, month: int) -> str:
        month_name = MONTH_NAMES.get(month, str(month))
        return f"# Monthly CFO Report\n\n**Period:** {month_name} {year}"

    def _net_worth_summary(self, snapshots: list) -> str:
        if not snapshots:
            return "## Net Worth Summary\n\nNo snapshot data available."

        totals: dict[str, float] = {}
        for snap in snapshots:
            if snap.market_value is not None:
                totals[snap.currency] = (
                    totals.get(snap.currency, 0) + snap.market_value
                )

        lines = ["## Net Worth Summary\n"]
        lines.append("| Currency | Total Value |")
        lines.append("|----------|-------------|")
        for currency in sorted(totals.keys()):
            lines.append(f"| {currency} | {totals[currency]:,.2f} |")
        return "\n".join(lines)

    def _domain_breakdown(self, assets: list, snapshots: list) -> str:
        if not assets:
            return "## Domain Breakdown\n\nNo asset data available."

        snap_by_asset: dict[str, list] = {}
        for snap in snapshots:
            snap_by_asset.setdefault(snap.asset_id, []).append(snap)

        domain_totals: dict[str, dict[str, float]] = {}
        for asset in assets:
            domain = asset.domain or "Uncategorized"
            currency = asset.currency
            asset_snaps = snap_by_asset.get(asset.id, [])
            if asset_snaps:
                latest = max(asset_snaps, key=lambda s: s.date)
                value = latest.market_value or 0
            else:
                value = asset.market_value or 0
            domain_totals.setdefault(domain, {})
            domain_totals[domain][currency] = (
                domain_totals[domain].get(currency, 0) + value
            )

        lines = ["## Domain Breakdown\n"]
        for domain in sorted(domain_totals.keys()):
            lines.append(f"### {domain}\n")
            for currency in sorted(domain_totals[domain].keys()):
                value = domain_totals[domain][currency]
                lines.append(f"- **{currency}:** {value:,.2f}")
            lines.append("")
        return "\n".join(lines)

    def _china_living_status(self, assets: list, snapshots: list) -> str:
        china_assets = [a for a in assets if a.domain == "China Living"]
        if not china_assets:
            return "## China Living Status\n\nNo China Living accounts found."

        snap_by_asset: dict[str, list] = {}
        for snap in snapshots:
            snap_by_asset.setdefault(snap.asset_id, []).append(snap)

        total_rmb = 0.0
        for asset in china_assets:
            asset_snaps = snap_by_asset.get(asset.id, [])
            if asset_snaps:
                latest = max(asset_snaps, key=lambda s: s.date)
                total_rmb += latest.market_value or 0
            else:
                total_rmb += asset.market_value or 0

        lines = ["## China Living Status\n"]
        lines.append(f"**RMB Balance:** ¥{total_rmb:,.2f}")
        lines.append(
            "\n_Safety cushion assessment requires rules configuration._"
        )
        return "\n".join(lines)

    def _uk_operations_status(self, assets: list, snapshots: list) -> str:
        uk_ops_assets = [a for a in assets if a.domain == "UK Operations"]
        if not uk_ops_assets:
            return "## UK Operations Status\n\nNo UK Operations accounts found."

        snap_by_asset: dict[str, list] = {}
        for snap in snapshots:
            snap_by_asset.setdefault(snap.asset_id, []).append(snap)

        accounts_summary: dict[str, dict] = {}
        for asset in uk_ops_assets:
            acct_id = asset.account_id
            if acct_id not in accounts_summary:
                accounts_summary[acct_id] = {
                    "name": asset.account_id,
                    "total": 0.0,
                    "currency": asset.currency,
                }
            asset_snaps = snap_by_asset.get(asset.id, [])
            if asset_snaps:
                latest = max(asset_snaps, key=lambda s: s.date)
                accounts_summary[acct_id]["total"] += (
                    latest.market_value or 0
                )
            else:
                accounts_summary[acct_id]["total"] += (
                    asset.market_value or 0
                )

        lines = ["## UK Operations Status\n"]
        for acct_id in sorted(accounts_summary.keys()):
            info = accounts_summary[acct_id]
            lines.append(
                f"- **{acct_id}:** {info['currency']} "
                f"{info['total']:,.2f}"
            )
        return "\n".join(lines)

    def _property_performance(self, property_data: dict = None) -> str:
        if not property_data:
            return "## Property Performance\n\nNo property data available."

        properties = property_data.get("properties", [])
        if not properties:
            return "## Property Performance\n\nNo property data available."

        lines = ["## Property Performance\n"]
        for prop in properties:
            name = prop.get("name", "Unknown Property")
            value = prop.get("estimated_value", 0)
            currency = prop.get("currency", "GBP")
            rent = prop.get("monthly_rent", 0)
            mortgage = prop.get("mortgage_balance", 0)

            lines.append(f"### {name}\n")
            lines.append(f"- **Estimated Value:** {currency} {value:,.2f}")
            lines.append(f"- **Monthly Rent:** {currency} {rent:,.2f}")
            lines.append(
                f"- **Mortgage Balance:** {currency} {mortgage:,.2f}"
            )
            equity = value - mortgage
            lines.append(f"- **Equity:** {currency} {equity:,.2f}")
            lines.append("")
        return "\n".join(lines)

    def _data_quality(self, accounts: list, snapshots: list) -> str:
        total_accounts = len(accounts)
        accounts_with_snapshots = set()
        for snap in snapshots:
            for account in accounts:
                for asset in account.assets or []:
                    if asset.id == snap.asset_id:
                        accounts_with_snapshots.add(account.id)
                        break

        covered = len(accounts_with_snapshots)
        coverage_pct = (
            (covered / total_accounts * 100) if total_accounts > 0 else 0
        )

        lines = ["## Data Quality\n"]
        lines.append(f"- **Total accounts:** {total_accounts}")
        lines.append(f"- **Accounts with snapshots:** {covered}")
        lines.append(f"- **Coverage:** {coverage_pct:.0f}%")

        if coverage_pct < 50:
            lines.append(
                "\n> **Confidence:** LOW — Less than 50% of accounts "
                "have current snapshot data."
            )
        elif coverage_pct < 80:
            lines.append(
                "\n> **Confidence:** MEDIUM — Partial snapshot coverage."
            )
        else:
            lines.append(
                "\n> **Confidence:** HIGH — Good snapshot coverage."
            )
        return "\n".join(lines)

    def _action_items(self) -> str:
        lines = ["## Action Items\n"]
        lines.append("1. Review and update any stale account snapshots")
        lines.append("2. Verify property valuation is current")
        lines.append(
            "3. Check currency exposure and rebalance if needed"
        )
        return "\n".join(lines)
