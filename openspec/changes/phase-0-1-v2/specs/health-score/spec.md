# Delta for Health Score

## ADDED Requirements

### Requirement: Composite Health Score
The system SHALL calculate a composite health score from individual dimension scores. The score SHALL be weighted by dimension importance and adjusted by data confidence.

#### Scenario: Calculate score with high confidence
- **GIVEN** two dimensions with scores [85, 60] and weights [0.25, 0.15]
- **WHEN** both dimensions have confidence="high"
- **THEN** the total score is calculated as weighted average (85*0.25 + 60*0.15) / (0.25+0.15) = 74.375

#### Scenario: Calculate score with low confidence
- **GIVEN** a dimension with score 85 and confidence="low"
- **WHEN** the score is calculated
- **THEN** the score is adjusted by confidence multiplier (0.5 for low)

### Requirement: Status-Based Scoring
The system SHALL map dimension status (green/yellow/red) to scores using configuration from settings.yaml. The lookup SHALL use `dim.status`, not `dim.name`.

#### Scenario: Red status uses configured score
- **GIVEN** a dimension with status="red" and score=85
- **WHEN** status_weights has red=20
- **THEN** the base score is 20, not 85

#### Scenario: Unknown status uses dimension score
- **GIVEN** a dimension with status="unknown"
- **WHEN** the score is calculated
- **THEN** the dimension's own score is used as fallback

### Requirement: Confidence Weighting
The system SHALL apply confidence multipliers to dimension scores:
- high: 1.0
- medium: 0.8
- low: 0.5

#### Scenario: Low confidence reduces score
- **GIVEN** a dimension with score 100 and confidence="low"
- **WHEN** the confidence multiplier is applied
- **THEN** the adjusted score is 50

### Requirement: Overall Confidence Level
The system SHALL calculate an overall confidence level based on individual dimension confidences:
- high: >= 0.80 average confidence
- medium: >= 0.50 average confidence
- low: < 0.50 average confidence

#### Scenario: Mixed confidence levels
- **GIVEN** two dimensions with confidence ["high", "low"]
- **WHEN** overall confidence is calculated
- **THEN** the average is (1.0 + 0.3) / 2 = 0.65 (medium)
