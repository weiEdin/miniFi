# Technical Design: Phase 5 — Safety Cushion & Cashflow

## Key Components

### 1. Safety Cushion Calculator (`src/core/cushion/calculator.py`)

```python
class SafetyCushionCalculator:
    def calculate_rmb(self, cash_balances: list, monthly_expenses: float) -> dict:
        """Calculate RMB safety cushion in months."""
        total_rmb = sum(b.amount for b in cash_balances if b.currency == "CNY")
        months_covered = total_rmb / monthly_expenses if monthly_expenses else 0
        target_months = 6  # configurable
        return {
            "total_cash": total_rmb,
            "monthly_expenses": monthly_expenses,
            "months_covered": months_covered,
            "target_months": target_months,
            "gap": max(0, target_months - months_covered) * monthly_expenses,
            "status": "green" if months_covered >= target_months else "red",
        }
```

### 2. Payment Pipeline Monitor (`src/core/cushion/pipeline.py`)

```python
class PaymentPipelineMonitor:
    def check_barclays(self, barclays_balance: float, chase_balance: float) -> dict:
        """Check if Barclays has enough, and if Chase can top up."""
        min_balance = 300  # from rules.yaml
        buffer_target = 500  # from rules.yaml

        return {
            "barclays_balance": barclays_balance,
            "barclays_minimum": min_balance,
            "barclays_headroom": barclays_balance - min_balance,
            "chase_balance": chase_balance,
            "chase_buffer_target": buffer_target,
            "can_top_up": chase_balance > buffer_target,
            "status": "green" if barclays_balance > min_balance else "red",
        }
```

### 3. Stress Test Module (`src/core/cushion/stress.py`)

```python
class StressTest:
    def currency_shock(self, positions: list, shock_pct: float) -> dict:
        """Simulate currency move impact."""
        # Apply shock_pct to each non-CNY position
        # Recalculate total in CNY

    def void_period(self, monthly_rent: float, months: int) -> dict:
        """Simulate rental void period impact."""
```

### 4. CLI Commands

```bash
minifi cushion
# Shows RMB safety cushion status

minifi pipeline
# Shows GBP payment pipeline status

minifi stress --type currency --shock 10
# Shows currency stress test results
```

## Rules (rules.yaml extension)

```yaml
cushion:
  rmb:
    monthly_expenses: 15000
    target_months: 6
  gbp:
    barclays_min: 300
    chase_buffer: 500
stress:
  currency_shock_pct: [5, 10]
  void_months: [1, 2, 3]
```

## Tests

- `test_safety_cushion.py` — RMB cushion calculation
- `test_payment_pipeline.py` — GBP pipeline monitoring
- `test_stress_test.py` — Stress test scenarios
- `test_cushion_cli.py` — CLI output
- `test_cushion_pipeline.py` — Integration test

## Dependencies

No new dependencies.
