# Delta for Rule Engine

## ADDED Requirements

### Requirement: RuleDefinition Dataclass
The system SHALL define a `RuleDefinition` dataclass with:
- `rule_id` (str) - unique identifier, supports dot notation (e.g., "alerts.balance_below")
- `rule_type` (str) - one of: threshold, ratio, staleness, custom
- `default_value` (Any)
- `unit` (str)
- `scope` (str) - one of: global, account, asset
- `description` (str)
- `related_analyzer` (str)

#### Scenario: Define rule with dot notation
- **GIVEN** a rule with `rule_id = "alerts.balance_below"`
- **WHEN** the rule is defined
- **THEN** the rule_id supports nested YAML path lookup

### Requirement: Three-Tier Rule Override
The system SHALL support three tiers of rule overrides:
1. Global rules (from rules.yaml)
2. Account-level overrides (from accounts.yaml)
3. Asset-level overrides (from asset attributes)

Higher tiers SHALL override lower tiers.

#### Scenario: Account override global
- **GIVEN** a global rule with `default_value = 300`
- **WHEN** an account defines `alerts.balance_below = 500`
- **THEN** the account-level value (500) is used for that account

#### Scenario: No override uses default
- **GIVEN** a global rule with `default_value = 300`
- **WHEN** an account does not define the rule
- **THEN** the global default (300) is used

### Requirement: Nested YAML Path Support
The system SHALL support nested YAML paths in rule lookups using dot notation. The `_get_nested_value()` method SHALL traverse nested dictionaries.

#### Scenario: Nested path lookup
- **GIVEN** an account with rules: `{alerts: {balance_below: 500}}`
- **WHEN** looking up rule_id "alerts.balance_below"
- **THEN** the value 500 is returned

#### Scenario: Missing nested path
- **GIVEN** an account with rules: `{staleness_days: 7}`
- **WHEN** looking up rule_id "alerts.balance_below"
- **THEN** the global default is returned (None from account level)

### Requirement: Unknown Rule Handling
The system SHALL raise a `ValueError` when requesting a rule_id that is not defined in any RuleDefinition.

#### Scenario: Request unknown rule
- **GIVEN** a rule engine with rules ["green_months", "yellow_months"]
- **WHEN** requesting rule_id "unknown_rule"
- **THEN** a ValueError is raised with message "Unknown rule_id: unknown_rule"

### Requirement: Analyzer Rules Lookup
The system SHALL provide a `get_analyzer_rules()` method that returns all rules related to a specific analyzer.

#### Scenario: Get liquidity rules
- **GIVEN** rules with `related_analyzer = "liquidity"`
- **WHEN** calling `get_analyzer_rules("liquidity")`
- **THEN** a dict of all liquidity-related rules is returned
