# Technical Design: Phase 3 — UK Investment Property

## Architecture Overview

Phase 3 adds property-specific data models and calculations on top of the existing write layer.

```
┌─────────────────────────────────────────────────────────┐
│                      CLI Layer                          │
│  minifi property add │ minifi property list              │
│  minifi property tx  │ minifi property pnl               │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│               Property Module                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  Valuation  │  │  Transaction│  │  Yield Calc │    │
│  │  Manager    │  │  Manager    │  │  & P&L      │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                    Write Layer                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │           SQLAlchemy + SQLite                    │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Key Components

### 1. New Models (`src/core/models.py`)

```python
class PropertyValuation(Base):
    __tablename__ = "property_valuations"
    __table_args__ = (
        UniqueConstraint("property_id", "date"),
    )

    id = Column(String, primary_key=True)
    property_id = Column(String, ForeignKey("assets.id"), nullable=False)
    date = Column(String, nullable=False)
    estimated_value = Column(Float, nullable=False)
    confidence = Column(String, default="estimated")
    source = Column(String, default="manual")
    notes = Column(Text)

class RentalTransaction(Base):
    __tablename__ = "rental_transactions"

    id = Column(String, primary_key=True)
    property_id = Column(String, ForeignKey("assets.id"), nullable=False)
    date = Column(String, nullable=False)
    tx_type = Column(String, nullable=False)  # income | expense
    category = Column(String, nullable=False)  # rent, maintenance, agent_fee, insurance, ground_rent, mortgage_interest, other
    amount = Column(Float, nullable=False)
    currency = Column(String, default="GBP")
    description = Column(Text)
    source_file = Column(String)
```

### 2. Property Config (accounts.yaml extension)

```yaml
- id: prop_uk_1
  name: "UK Rental Property"
  asset_type: property
  currency: GBP
  domain: UK_INVESTMENTS
  role: INVESTMENT_PROPERTY
  property_config:
    address: "123 Example St, London"
    bedrooms: 2
    mortgage_balance: 250000
    mortgage_rate: 4.5
    monthly_rent: 1500
    letting_agent_pct: 10
```

### 3. Yield Calculator (`src/core/property/yield_calculator.py`)

```python
class YieldCalculator:
    @staticmethod
    def gross_yield(annual_rent: float, property_value: float) -> float:
        return (annual_rent / property_value) * 100 if property_value else 0

    @staticmethod
    def net_yield(
        annual_rent: float,
        annual_expenses: float,
        property_value: float,
    ) -> float:
        net_income = annual_rent - annual_expenses
        return (net_income / property_value) * 100 if property_value else 0

    @staticmethod
    def cash_on_cash_return(
        annual_net_cashflow: float,
        total_cash_invested: float,
    ) -> float:
        return (
            (annual_net_cashflow / total_cash_invested) * 100
            if total_cash_invested else 0
        )

    @staticmethod
    def ltv(mortgage_balance: float, property_value: float) -> float:
        return (mortgage_balance / property_value) * 100 if property_value else 0

    @staticmethod
    def interest_coverage(
        annual_rent: float, annual_mortgage_interest: float
    ) -> float:
        return (
            annual_rent / annual_mortgage_interest
            if annual_mortgage_interest else float("inf")
        )
```

### 4. P&L Generator (`src/core/property/pnl.py`)

```python
class PropertyPnL:
    @staticmethod
    def generate(
        property_id: str,
        year: int,
        valuations: list,
        transactions: list,
    ) -> dict:
        """Generate annual P&L for a property."""
        income = [t for t in transactions if t.tx_type == "income"]
        expenses = [t for t in transactions if t.tx_type == "expense"]

        total_income = sum(t.amount for t in income)
        total_expenses = sum(t.amount for t in expenses)
        net_income = total_income - total_expenses

        by_category = {}
        for t in expenses:
            by_category[t.category] = by_category.get(t.category, 0) + t.amount

        return {
            "property_id": property_id,
            "year": year,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_income": net_income,
            "expense_breakdown": by_category,
        }
```

## CLI Commands

### `minifi property add`
```bash
minifi property add \
  --id prop_uk_1 \
  --name "2BR Flat, London" \
  --address "123 Example St" \
  --bedrooms 2 \
  --mortgage-balance 250000 \
  --mortgage-rate 4.5
```

### `minifi property list`
```bash
minifi property list
# Output: property_id | name | value | LTV | gross_yield
```

### `minifi property tx`
```bash
minifi property tx \
  --property prop_uk_1 \
  --type income \
  --category rent \
  --amount 1500 \
  --date 2026-01-15
```

### `minifi property pnl`
```bash
minifi property pnl --property prop_uk_1 --year 2026
# Output: P&L statement with income, expenses, net, yields
```

## Data Flow

### Valuation Update Flow
```
minifi property add-valuation --property prop_uk_1 --value 350000
  → Validate property exists
  → Write PropertyValuation record
  → Return confirmation
```

### Transaction Recording Flow
```
minifi property tx --property prop_uk_1 --type income --category rent --amount 1500
  → Validate property exists
  → Write RentalTransaction record
  → Return confirmation
```

### P&L Generation Flow
```
minifi property pnl --property prop_uk_1 --year 2026
  → Query PropertyValuation for start/end of year
  → Query RentalTransaction for the year
  → Calculate gross/net yields, LTV, interest coverage
  → Generate P&L summary
  → Print formatted output
```

## Tests

### Unit Tests
- `test_property_valuation.py` — Test valuation CRUD
- `test_rental_transactions.py` — Test transaction recording
- `test_yield_calculator.py` — Test all yield calculations
- `test_property_pnl.py` — Test P&L generation

### Integration Tests
- `test_property_pipeline.py` — Full flow: add property → valuations → transactions → P&L

## Dependencies

No new dependencies. Extends existing models and write layer.
