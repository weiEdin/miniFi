# Phase 0-1 v2 Implementation Tasks

## 1. Project Initialization

- [ ] 1.1 Create pyproject.toml with build-backend = "setuptools.build_meta"
- [ ] 1.2 Create requirements.txt (production dependencies only)
- [ ] 1.3 Create requirements-dev.txt (includes -r requirements.txt + dev tools)
- [ ] 1.4 Create .gitignore
- [ ] 1.5 Create src/main.py as re-export from src.cli.main
- [ ] 1.6 Create directory structure with __init__.py files

## 2. SQLAlchemy Data Models

- [ ] 2.1 Create tests/conftest.py with db_session fixture
- [ ] 2.2 Create src/core/models.py with Base, Account, Asset, AssetSnapshot, FxRate, Document, SourceRecord, ActionLog
- [ ] 2.3 Create tests/unit/test_models.py with tests for all models
- [ ] 2.4 Run tests and verify 5 tests pass

## 3. Database Connection Management

- [ ] 3.1 Create src/core/db.py with init_db() (test-friendly, uses create_all)
- [ ] 3.2 Add init_db_with_alembic() for production use
- [ ] 3.3 Add get_engine(), get_session(), reset_db() functions
- [ ] 3.4 Create tests/unit/test_db.py with tests for all functions
- [ ] 3.5 Run tests and verify 3 tests pass

## 4. Plugin Registry

- [ ] 4.1 Create src/plugins/assets/base.py with AssetBase abstract class
- [ ] 4.2 Create src/plugins/ingestors/base.py with IngestorBase and ParsedRecord
- [ ] 4.3 Create src/plugins/analyzers/base.py with AnalyzerBase and HealthDimension
- [ ] 4.4 Create src/plugins/reporters/base.py with ReporterBase
- [ ] 4.5 Create src/core/registry.py with PluginRegistry
- [ ] 4.6 Create src/plugins/ingestors/registry.py with IngestorRegistry
- [ ] 4.7 Create tests/unit/test_registry.py with tests for all registries
- [ ] 4.8 Run tests and verify 7 tests pass

## 5. YAML Configuration Loading

- [ ] 5.1 Create src/core/schemas.py with all Pydantic v2 models
- [ ] 5.2 Create config/accounts.yaml with owner field
- [ ] 5.3 Create config/rules.yaml with nested structure
- [ ] 5.4 Create config/reports.yaml
- [ ] 5.5 Create config/settings.yaml with health_score config
- [ ] 5.6 Create src/core/config.py with load functions
- [ ] 5.7 Create tests/unit/test_config.py
- [ ] 5.8 Create tests/unit/test_schemas.py
- [ ] 5.9 Run tests and verify 7 tests pass

## 6. Rule Engine

- [ ] 6.1 Create src/core/rule_engine.py with RuleDefinition and RuleEngine
- [ ] 6.2 Implement _get_nested_value() for dot notation support
- [ ] 6.3 Implement load() with three-tier override
- [ ] 6.4 Implement get() with ValueError for unknown rules
- [ ] 6.5 Create tests/unit/test_rule_engine.py
- [ ] 6.6 Run tests and verify 5 tests pass

## 7. FinancialSnapshot

- [ ] 7.1 Create src/core/snapshot.py with FinancialSnapshot dataclass
- [ ] 7.2 Implement helper methods (get_assets_by_account, etc.)
- [ ] 7.3 Create tests/unit/test_snapshot.py
- [ ] 7.4 Run tests and verify 1 test passes

## 8. Alembic Database Migrations

- [ ] 8.1 Install alembic and run alembic init
- [ ] 8.2 Configure alembic.ini
- [ ] 8.3 Update alembic/env.py to import models
- [ ] 8.4 Create initial migration with alembic revision --autogenerate
- [ ] 8.5 Create src/core/migration.py with helper functions
- [ ] 8.6 Run migration on test database

## 9. Composite Health Score

- [ ] 9.1 Create src/core/health_score.py with HealthScoreCalculator
- [ ] 9.2 Implement calculate() with status-based scoring
- [ ] 9.3 Implement confidence weighting
- [ ] 9.4 Create tests/unit/test_health_score.py
- [ ] 9.5 Run tests and verify 3 tests pass

## 10. CLI Doctor Command

- [ ] 10.1 Create src/cli/doctor.py with validate_references()
- [ ] 10.2 Implement parser_id validation
- [ ] 10.3 Implement analyzer_id validation
- [ ] 10.4 Create src/cli/main.py with Click commands
- [ ] 10.5 Create tests/unit/test_doctor.py
- [ ] 10.6 Run tests and verify 3 tests pass

## 11. Integration Test

- [ ] 11.1 Create tests/integration/test_pipeline.py
- [ ] 11.2 Test full flow: config → DB → rule engine → health score
- [ ] 11.3 Run test and verify 1 test passes

## 12. Final Verification

- [ ] 12.1 Run all unit tests: pytest tests/unit/ -v
- [ ] 12.2 Run integration tests: pytest tests/integration/ -v
- [ ] 12.3 Run linter: ruff check src/
- [ ] 12.4 Verify all tests pass
