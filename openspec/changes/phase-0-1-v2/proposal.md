# Phase 0-1 v2: Project Scaffolding + Data Infrastructure

## Why

miniFi needs a solid foundation before implementing any features. This phase establishes:
- Database schema with all core tables
- Plugin registry system for extensibility
- Configuration loading with validation
- Rule engine with nested YAML support
- Health score calculation
- CLI tools for validation

Without this foundation, subsequent phases cannot proceed.

## What Changes

- **New Project Structure**: Python package with src layout, tests, configs
- **Database Layer**: SQLAlchemy models for Account, Asset, Snapshot, FxRate, Document, SourceRecord, ActionLog
- **Plugin System**: Registry pattern for assets, ingestors, analyzers, reporters
- **Configuration**: YAML loading with Pydantic v2 validation
- **Rule Engine**: Three-tier override (global → account → asset) with nested path support
- **Health Score**: Composite scoring with confidence weighting
- **CLI**: `minifi doctor` for config validation

## Capabilities

### New Capabilities
- `database-schema` - SQLAlchemy data models and migration support
- `plugin-registry` - Extensible plugin registration system
- `config-loading` - YAML configuration with Pydantic v2 validation
- `rule-engine` - Rule engine with nested YAML path support
- `health-score` - Composite health score calculation
- `cli-doctor` - Configuration validation command

### Modified Capabilities
- None (initial build)

## Impact

- **Code**: New Python modules in src/core/, src/plugins/, src/cli/
- **Config**: New YAML files in config/
- **Tests**: Unit tests for each module, integration test
- **Dependencies**: sqlalchemy, alembic, pydantic, pyyaml, click
