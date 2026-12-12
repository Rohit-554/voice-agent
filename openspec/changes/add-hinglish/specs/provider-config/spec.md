# Spec Delta

## ADDED Requirements

### Requirement: Agent language setting
The system SHALL read `AGENT_LANGUAGE` with values `en` (default) and `hi`, SHALL reject any other value at startup, and SHALL pick a Kokoro voice for the language unless `KOKORO_VOICE` is set.

#### Scenario: Hindi with default voice
- **WHEN** `AGENT_LANGUAGE=hi` and `KOKORO_VOICE` is not set
- **THEN** the agent uses the Hindi voice `hf_alpha`

#### Scenario: Unsupported language
- **WHEN** `AGENT_LANGUAGE=fr`
- **THEN** the server does not start and the error lists the supported values
