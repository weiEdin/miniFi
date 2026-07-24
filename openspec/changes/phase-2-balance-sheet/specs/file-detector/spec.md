# Delta for File Detector

## ADDED Requirements

### Requirement: File Format Detection
The system SHALL provide a `FileDetector` class with a `detect()` method:
- Phase 2: Returns `None` for all files (manual input only)
- Future: Will detect CSV, PDF, XML formats based on extension and content

#### Scenario: Phase 2 detection
- **GIVEN** any file path
- **WHEN** `FileDetector.detect(file_path)` is called
- **THEN** `None` is returned

### Requirement: Future Detection Capabilities
The system SHALL support future detection of:
- CSV files: `.csv` extension
- Excel files: `.xlsx`, `.xls` extension
- PDF files: `.pdf` extension
- IBKR Flex XML: `.xml` extension with Flex Query structure

#### Scenario: Future CSV detection
- **GIVEN** a file "barclays_jan.csv"
- **WHEN** detection is implemented
- **THEN** returns "csv_generic" parser_id

### Requirement: Parser Selection
The system SHALL use the account's `ingest.parser` field as primary indicator:
- If account specifies parser → use that parser
- If not specified → use FileDetector to auto-detect

#### Scenario: Account-specified parser
- **GIVEN** account has `parser: csv_barclays`
- **WHEN** importing a file for that account
- **THEN** use csv_barclays parser regardless of file extension

#### Scenario: Auto-detection fallback
- **GIVEN** account has no parser specified
- **WHEN** importing a file
- **THEN** use FileDetector to determine parser
