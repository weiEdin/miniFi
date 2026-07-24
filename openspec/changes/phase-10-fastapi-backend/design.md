# Phase 10: FastAPI Backend - Design

## Overview

This design document specifies the implementation details for Phase 10: FastAPI Backend. The goal is to create a REST API that serves data to the React frontend.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend                        │
│  Dashboard │ Assets │ Health │ Reports │ Import │ Rules  │
└─────────────────────────────────────────────────────────┘
                           │
                      REST API
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  FastAPI Backend                         │
│  /api/dashboard │ /api/assets │ /api/health │ ...        │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                Core Engine                               │
│  SnapshotBuilder │ HealthScoreCalculator │ WriteLayer    │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                  Data Layer                              │
│  Database (SQLite) │ Config (YAML)                       │
└─────────────────────────────────────────────────────────┘
```

## API Endpoints

### 1. GET /api/dashboard

**Response:**
```json
{
  "net_worth": 150000.00,
  "net_worth_currency": "CNY",
  "health_score": 75.5,
  "health_status": "green",
  "last_updated": "2024-01-15T10:30:00",
  "account_count": 4,
  "asset_count": 12
}
```

### 2. GET /api/assets

**Response:**
```json
{
  "accounts": [
    {
      "id": "acct_barclays",
      "name": "Barclays Current Account",
      "currency": "GBP",
      "domain": "UK_OPERATIONS",
      "assets": [
        {
          "id": "asset_barclays_cash",
          "name": "Cash",
          "asset_type": "cash",
          "market_value": 1500.00,
          "currency": "GBP",
          "last_updated": "2024-01-15"
        }
      ]
    }
  ]
}
```

### 3. GET /api/health

**Response:**
```json
{
  "overall_score": 75.5,
  "overall_status": "green",
  "confidence": "high",
  "dimensions": [
    {
      "dimension": "staleness",
      "score": 90.0,
      "status": "green",
      "confidence": "high",
      "message": "All data is fresh"
    },
    {
      "dimension": "liquidity",
      "score": 85.0,
      "status": "green",
      "confidence": "high",
      "message": "8.5 months of expenses covered"
    }
  ]
}
```

### 4. GET /api/reports

**Response:**
```json
{
  "reports": [
    {
      "id": "weekly_check",
      "name": "Weekly Check",
      "last_generated": "2024-01-15T10:30:00",
      "status": "generated"
    },
    {
      "id": "monthly_cfo",
      "name": "Monthly CFO Report",
      "last_generated": null,
      "status": "pending"
    }
  ]
}
```

### 5. POST /api/import

**Request:**
```json
{
  "account_id": "acct_barclays",
  "file_path": "/path/to/statement.csv"
}
```

**Response:**
```json
{
  "status": "success",
  "records_imported": 45,
  "message": "Imported 45 records from statement.csv"
}
```

### 6. GET /api/rules

**Response:**
```json
{
  "rules": [
    {
      "rule_id": "alerts.balance_below",
      "rule_type": "threshold",
      "value": 300,
      "unit": "currency",
      "scope": "account:acct_barclays",
      "description": "Alert when balance falls below this amount"
    }
  ]
}
```

### 7. PUT /api/rules/{rule_id}

**Request:**
```json
{
  "value": 500
}
```

**Response:**
```json
{
  "status": "updated",
  "rule_id": "alerts.balance_below",
  "old_value": 300,
  "new_value": 500
}
```

## File Structure

```
src/api/
├── __init__.py
├── app.py              # FastAPI application setup
├── routes/
│   ├── __init__.py
│   ├── dashboard.py    # GET /api/dashboard
│   ├── assets.py       # GET /api/assets
│   ├── health.py       # GET /api/health
│   ├── reports.py      # GET /api/reports
│   ├── import_cmd.py   # POST /api/import
│   └── rules.py        # GET/PUT /api/rules
src/cli/
└── serve.py            # minifi serve command
tests/
├── test_api_setup.py
├── test_dashboard_api.py
├── test_assets_api.py
├── test_health_api.py
├── test_reports_api.py
├── test_import_api.py
└── test_rules_api.py
```

## Dependencies

Add to `pyproject.toml`:
```toml
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
]
```

## Testing Strategy

- Unit tests for each API endpoint with mocked dependencies
- Integration tests for API workflows
- Test CORS configuration
- Test error handling (404, 500, etc.)
- Test request/response schemas

## Migration

No schema changes needed. Uses existing tables and services.