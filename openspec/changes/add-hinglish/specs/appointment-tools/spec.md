# Spec Delta

## ADDED Requirements

### Requirement: Spoken times in Hindi
When the agent language is Hindi, the system SHALL return each slot's spoken time in Hindi with the period of the day, using डेढ़ for 1:30, ढाई for 2:30 and साढ़े for other half hours.

#### Scenario: Morning half hour
- **WHEN** a 10:30 slot is listed
- **THEN** its spoken time is "सुबह साढ़े दस बजे"

#### Scenario: Afternoon special half hour
- **WHEN** a 13:30 slot is listed
- **THEN** its spoken time is "दोपहर डेढ़ बजे"
