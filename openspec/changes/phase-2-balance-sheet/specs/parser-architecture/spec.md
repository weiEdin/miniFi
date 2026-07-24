# Delta for Parser Architecture

## ADDED Requirements

### Requirement: Parser Readiness
The system SHALL store parser configuration in accounts.yaml, ready for future parsers:

```yaml
- id: acct_barclays
  ingest:
    method: document
    parser: csv_generic  # Ready for future implementation
```

#### Scenario: Store parser config
- **GIVEN** an account with `parser: csv_generic`
- **WHEN** config is loaded
- **THEN** parser field is stored but not used in Phase 2

### Requirement: File Detector Placeholder
The system SHALL provide a `FileDetector.detect()` method that:
- Accepts a file path
- Returns `None` in Phase 2 (no automatic detection)
- Returns `parser_id` in future phases

#### Scenario: Phase 2 returns None
- **GIVEN** a CSV file "test.csv"
- **WHEN** `FileDetector.detect(Path("test.csv"))` is called
- **THEN** `None` is returned

### Requirement: Parser Registry Ready
The system SHALL maintain the IngestorRegistry from Phase 1:
- Ready to register parsers when implemented
- Validates parser_id references in accounts.yaml
- Doctor command checks parser references

#### Scenario: Doctor validates parser references
- **GIVEN** account references parser "csv_generic"
- **WHEN** parser is not registered in IngestorRegistry
- **THEN** `minifi doctor` reports warning about unregistered parser

### Requirement: Future Parser Interface
The system SHALL document the IngestorBase interface for future parsers:

```python
class IngestorBase(ABC):
    parser_id: str
    parser_name: str
    
    @abstractmethod
    def detect(self, file_path: Path) -> bool:
        """Return True if this parser can handle the file."""
        pass
    
    @abstractmethod
    def parse(self, file_path: Path) -> list[ParsedRecord]:
        """Parse file and return list of records."""
        pass
```

#### Scenario: Future parser implementation
- **GIVEN** a new CSV parser class inheriting from IngestorBase
- **WHEN** registered via IngestorRegistry.register()
- **THEN** parser is available for file import
