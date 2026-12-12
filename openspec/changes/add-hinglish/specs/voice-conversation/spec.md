# Spec Delta

## ADDED Requirements

### Requirement: Hinglish conversation
When the agent language is Hindi, the system SHALL understand callers speaking Hindi or Hinglish and SHALL reply in everyday Hinglish written in Devanagari, spoken with a Hindi voice.

#### Scenario: Caller asks in Hinglish
- **WHEN** the caller says "आप कौन से treatments offer करते हो?"
- **THEN** the agent lists the clinic's services in Hinglish, written in Devanagari

#### Scenario: English loanwords
- **WHEN** a reply contains an English word such as "appointment"
- **THEN** it is written in Devanagari, as "अपॉइंटमेंट", so the Hindi voice pronounces it
