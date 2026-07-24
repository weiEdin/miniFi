# Delta for Plugin Registry

## ADDED Requirements

### Requirement: AssetBase Abstract Class
The system SHALL provide an `AssetBase` abstract class that all asset type plugins MUST inherit from. The class SHALL define:
- Class attributes: `asset_type_id` (str), `asset_type_name` (str)
- Abstract methods: `get_balance(date)`, `get_holdings(date)`, `get_liquidity_tier()`

#### Scenario: Define asset plugin
- **GIVEN** a new asset type (e.g., cryptocurrency)
- **WHEN** a class inherits from AssetBase and implements all abstract methods
- **THEN** the class can be registered as an asset plugin

### Requirement: IngestorBase Abstract Class
The system SHALL provide an `IngestorBase` abstract class that all data ingestor plugins MUST inherit from. The class SHALL define:
- Class attributes: `parser_id` (str), `parser_name` (str)
- Abstract methods: `detect(file_path)`, `parse(file_path)`
- Returns: `list[ParsedRecord]`

#### Scenario: Define ingestor plugin
- **GIVEN** a new file format (e.g., JSON export)
- **WHEN** a class inherits from IngestorBase and implements all abstract methods
- **THEN** the class can be registered as an ingestor plugin

### Requirement: AnalyzerBase Abstract Class
The system SHALL provide an `AnalyzerBase` abstract class that all health analyzer plugins MUST inherit from. The class SHALL define:
- Class attributes: `analyzer_id` (str), `analyzer_name` (str)
- Abstract method: `analyze(snapshot) -> HealthDimension`

#### Scenario: Define analyzer plugin
- **GIVEN** a new health dimension (e.g., tax optimization)
- **WHEN** a class inherits from AnalyzerBase and implements the analyze method
- **THEN** the class can be registered as an analyzer plugin

### Requirement: PluginRegistry
The system SHALL provide a `PluginRegistry` class that manages all plugin registrations. The registry SHALL:
- Maintain separate dictionaries for assets, analyzers, and reporters
- Auto-read class-level IDs when registering
- Raise ValueError if ID is not defined
- Support clearing all registrations (for testing)

#### Scenario: Register asset plugin
- **GIVEN** an AssetBase subclass with `asset_type_id = "crypto"`
- **WHEN** `PluginRegistry.register_asset(CryptoAsset)` is called
- **THEN** the class is stored and retrievable via `PluginRegistry.get_asset_class("crypto")`

#### Scenario: Register without ID
- **GIVEN** an AssetBase subclass without `asset_type_id`
- **WHEN** `PluginRegistry.register_asset(SomeAsset)` is called
- **THEN** a ValueError is raised

### Requirement: IngestorRegistry
The system SHALL provide an `IngestorRegistry` class that manages ingestor plugins. The registry SHALL:
- Auto-read `parser_id` from class attributes
- Support optional config per parser
- Validate that account configurations reference registered parsers

#### Scenario: Register ingestor
- **GIVEN** an IngestorBase subclass with `parser_id = "csv_generic"`
- **WHEN** `IngestorRegistry.register(CsvParser)` is called
- **THEN** the parser is stored and retrievable

#### Scenario: Validate account parser references
- **GIVEN** a registered parser "csv_generic"
- **WHEN** validating an account config that references "unknown_parser"
- **THEN** a ValueError is raised listing the invalid reference

### Requirement: ParsedRecord Dataclass
The system SHALL define a `ParsedRecord` dataclass for ingestor output with fields:
- `source_type` (str)
- `raw_json` (str)
- `confidence` (float, default 1.0)

#### Scenario: Create parsed record
- **GIVEN** parsed transaction data
- **WHEN** a ParsedRecord is created
- **THEN** it contains source_type, raw_json, and confidence
