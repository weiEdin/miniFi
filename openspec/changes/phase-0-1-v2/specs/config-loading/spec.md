# Delta for Configuration Loading

## ADDED Requirements

### Requirement: YAML Configuration Files
The system SHALL support the following YAML configuration files:
- `config/accounts.yaml` - Account definitions
- `config/rules.yaml` - Rule definitions
- `config/reports.yaml` - Report templates
- `config/settings.yaml` - Global settings

#### Scenario: Load accounts config
- **GIVEN** a valid accounts.yaml file
- **WHEN** `load_accounts_config()` is called
- **THEN** an AccountsConfig Pydantic model is returned with all accounts

#### Scenario: Load invalid config
- **GIVEN** an accounts.yaml with missing required fields
- **WHEN** `load_accounts_config()` is called
- **THEN** a ValidationError is raised with field-specific errors

### Requirement: Pydantic v2 Validation
The system SHALL use Pydantic v2 models to validate all YAML configurations. The models SHALL:
- Use `model_validate()` for deserialization
- Use `model_dump()` for serialization
- Include field validators where appropriate

#### Scenario: Validate account type
- **GIVEN** an account with `account_type: "invalid"`
- **WHEN** the config is validated
- **THEN** a ValidationError is raised indicating invalid account type

#### Scenario: Validate currency
- **GIVEN** an account with `currency: "XYZ"`
- **WHEN** the config is validated
- **THEN** a ValidationError is raised indicating invalid currency

### Requirement: AccountsConfig Model
The system SHALL define an `AccountsConfig` model with:
- `owner` (str, default "wei")
- `accounts` (List[AccountConfig])

Each `AccountConfig` SHALL have:
- `id` (str, required)
- `name` (str, required)
- `account_type` (AccountType enum, required)
- `currency` (str, required, validated)
- `asset_type` (str, required)
- Optional fields: institution, country, domain, role, owner, rules, ingest

#### Scenario: Account with owner override
- **GIVEN** an account with `owner: "partner"`
- **WHEN** the account is loaded
- **THEN** the account's owner field overrides the default

### Requirement: RulesConfig Model
The system SHALL define a `RulesConfig` model that validates the rules.yaml structure. Rules SHALL be organized by dimension (liquidity, alerts, concentration, etc.).

#### Scenario: Load rules config
- **GIVEN** a valid rules.yaml file
- **WHEN** `load_rules_config()` is called
- **THEN** a RulesConfig model is returned with all rule definitions

### Requirement: ReportsConfig Model
The system SHALL define a `ReportsConfig` model that validates report templates. Each template SHALL have sections with analyzer_id references.

#### Scenario: Load reports config
- **GIVEN** a valid reports.yaml file
- **WHEN** `load_reports_config()` is called
- **THEN** a ReportsConfig model is returned with all templates

### Requirement: SettingsConfig Model
The system SHALL define a `SettingsConfig` model with:
- `base_currency` (str, default "CNY")
- `fx_provider` (str, default "frankfurter")
- `health_score` (HealthScoreConfig)
- `transfer_matching` (TransferMatchingConfig)

#### Scenario: Load settings config
- **GIVEN** a valid settings.yaml file
- **WHEN** `load_settings_config()` is called
- **THEN** a SettingsConfig model is returned with all settings

### Requirement: Config Path Resolution
The system SHALL resolve config paths relative to the project root directory, not the current working directory.

#### Scenario: Load config from different directory
- **GIVEN** the current working directory is /tmp
- **WHEN** `load_accounts_config()` is called without a path
- **THEN** the config is loaded from <project_root>/config/accounts.yaml
