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

### Requirement: Sarvam speech for Hindi
When `AGENT_LANGUAGE=hi` and `SARVAM_API_KEY` is set, the system SHALL use Sarvam for speech-to-text and text-to-speech. In every other case it SHALL use Whisper and Kokoro.

#### Scenario: Hindi with a Sarvam key
- **WHEN** `AGENT_LANGUAGE=hi` and `SARVAM_API_KEY` is set
- **THEN** callers are transcribed by Sarvam `saaras:v4` and hear a Sarvam `bulbul:v3` voice

#### Scenario: English with a Sarvam key
- **WHEN** `AGENT_LANGUAGE=en` and `SARVAM_API_KEY` is set
- **THEN** the agent still uses Whisper and Kokoro
