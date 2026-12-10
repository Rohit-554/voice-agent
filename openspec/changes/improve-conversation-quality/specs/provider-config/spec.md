# Spec Delta

## ADDED Requirements

### Requirement: Automatic LLM backup
When keys for both LLM providers are configured, the system SHALL switch to the other provider as soon as the active one reports a rate-limit, quota, server or connection error, SHALL produce the reply for the failed turn with the backup, and SHALL return to the chosen provider after a cool-down.

#### Scenario: Groq rate limit mid-call
- **WHEN** Groq answers a turn with HTTP 429 and a Gemini key is configured
- **THEN** the caller gets that turn's reply from Gemini within about a second, without Groq's retry delay

#### Scenario: Return to the primary
- **WHEN** 60 seconds have passed since the switch
- **THEN** the next turn is sent to Groq again

#### Scenario: Single provider
- **WHEN** only a Groq key is configured
- **THEN** no backup is used and Groq keeps its normal retries
