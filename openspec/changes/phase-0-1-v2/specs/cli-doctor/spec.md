# Delta for CLI Doctor Command

## ADDED Requirements

### Requirement: Validate Parser References
The system SHALL validate that all parser_id references in accounts.yaml are registered in IngestorRegistry.

#### Scenario: Valid parser reference
- **GIVEN** a registered parser "csv_generic"
- **WHEN** an account references parser_id "csv_generic"
- **THEN** validation passes

#### Scenario: Invalid parser reference
- **GIVEN** an unregistered parser "unknown_parser"
- **WHEN** an account references parser_id "unknown_parser"
- **THEN** validation fails with error listing the invalid reference

### Requirement: Validate Analyzer References
The system SHALL validate that all analyzer_id references in reports.yaml are registered in PluginRegistry.

#### Scenario: Valid analyzer reference
- **GIVEN** a registered analyzer "analyzer_liquidity"
- **WHEN** a report section references analyzer_id "analyzer_liquidity"
- **THEN** validation passes

#### Scenario: Invalid analyzer reference
- **GIVEN** an unregistered analyzer "analyzer_unknown"
- **WHEN** a report section references analyzer_id "analyzer_unknown"
- **THEN** validation fails with error listing the invalid reference

### Requirement: Doctor Command Output
The system SHALL provide a `minifi doctor` CLI command that:
1. Loads all configurations
2. Validates parser references
3. Validates analyzer references
4. Prints results with ✅ (success) or ❌ (failure) indicators

#### Scenario: All references valid
- **GIVEN** valid configurations and registered plugins
- **WHEN** `minifi doctor` is executed
- **THEN** output shows "✅ All references valid"

#### Scenario: Reference errors found
- **GIVEN** an account with invalid parser reference
- **WHEN** `minifi doctor` is executed
- **THEN** output shows "❌ Found reference errors:" followed by the error details
