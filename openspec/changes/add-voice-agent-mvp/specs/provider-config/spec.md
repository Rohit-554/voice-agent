# Spec Delta

## Purpose

Lets a developer choose which free cloud providers power speech recognition and the language model, and catches missing or wrong configuration before a session starts.

## ADDED Requirements

### Requirement: Configuration from environment
The system SHALL read provider choice, model names and API keys from environment variables, loading a local `.env` file when present. The repository SHALL include an example file listing every variable name with no secret values.

#### Scenario: Example file
- **WHEN** a developer copies the example file to `.env` and fills in a Groq key
- **THEN** the agent starts with default providers and no other changes

### Requirement: Selectable LLM provider
The system SHALL support Groq and Gemini as LLM providers, selected by an environment variable, defaulting to Groq.

#### Scenario: Default provider
- **WHEN** no LLM provider is configured
- **THEN** the agent uses Groq

#### Scenario: Gemini selected
- **WHEN** the LLM provider is set to gemini and a Gemini key is present
- **THEN** the agent uses Gemini and Groq is used only for speech recognition

### Requirement: Startup validation
The system SHALL refuse to start, with a message naming the missing variable and where to get a free key, when a key required by the selected providers is absent. Error messages and logs SHALL never print key values.

#### Scenario: Missing key
- **WHEN** the agent starts without the key its selected provider needs
- **THEN** it exits before serving the page, naming the variable and the provider's signup URL

#### Scenario: Unknown provider
- **WHEN** the LLM provider variable has an unsupported value
- **THEN** startup fails with a message listing the supported values

### Requirement: Local-only components
The system SHALL run voice activity detection, end-of-turn detection, text-to-speech and the browser transport on the local machine without any API key.

#### Scenario: No TTS key needed
- **WHEN** the agent runs with only STT and LLM keys configured
- **THEN** the agent speaks replies

### Requirement: Optional GPU text-to-speech
The system SHALL run text-to-speech on an NVIDIA GPU when the optional GPU runtime is installed and the device setting allows it, and SHALL fall back to the CPU with a warning when a GPU is requested but unavailable.

#### Scenario: GPU runtime installed
- **WHEN** the GPU runtime is installed and the TTS device is `auto` or `cuda`
- **THEN** speech is synthesised on the GPU

#### Scenario: GPU requested without the runtime
- **WHEN** the TTS device is `cuda` and the GPU runtime is not installed
- **THEN** the agent logs a warning pointing to the setup instructions and speaks using the CPU
