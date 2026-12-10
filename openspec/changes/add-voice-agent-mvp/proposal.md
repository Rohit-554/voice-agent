# Proposal

## Why

Open-source voice agent platforms either need paid APIs to try or need a strong GPU to run locally. Developers in markets like India, and anyone learning voice AI, need an agent that runs end to end at zero cost on an ordinary laptop. Free tiers from Groq and Gemini plus local VAD, turn detection and TTS now make that possible.

## What Changes

- Add a browser-based voice agent: the user opens a local page, speaks, and hears spoken replies with interruption support.
- Speech-to-text and the LLM use free cloud tiers (Groq by default, Gemini as an alternative LLM), chosen by configuration.
- VAD, end-of-turn detection, text-to-speech and the WebRTC transport run locally with no paid service.
- Ship one working example use case: a clinic receptionist that checks open slots and books appointments in a local SQLite database.
- Save a transcript of each conversation to disk.
- Check configuration at startup and fail with a clear message when a required key is missing.

## Capabilities

### New Capabilities
- `voice-conversation`: real-time spoken conversation in the browser, including greeting, turn-taking, interruptions and latency reporting.
- `provider-config`: selecting free STT and LLM providers through configuration and validating keys at startup.
- `appointment-tools`: example tools the agent calls to list open slots and book appointments, backed by local storage.
- `call-transcripts`: persisting a per-conversation transcript to the local filesystem.

### Modified Capabilities

None. This is the first change in the project.

## Impact

- New Python package and entry point; dependency on `pipecat-ai` with the groq, google, kokoro, local-smart-turn, runner and webrtc extras.
- New local files at runtime: SQLite database, transcripts folder, downloaded Kokoro and smart-turn model files.
- External network calls only to the configured STT and LLM providers.
