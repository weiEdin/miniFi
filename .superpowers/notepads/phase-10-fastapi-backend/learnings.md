# Learnings - Phase 10 FastAPI Backend

## Task 10.2: Dashboard API
- `MagicMock(name="x")` does NOT set `.name` attribute — use real `HealthDimension` objects instead
- SettingsConfig() defaults provide realistic test data without manual mock setup
- Each analyzer self-registers via `PluginRegistry.register_analyzer()` at module import
- Use `PluginRegistry._analyzers` to iterate all registered analyzers
- Importing analyzer modules in route file triggers registration
