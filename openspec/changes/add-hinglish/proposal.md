# Proposal

## Why

Most callers to an Indian clinic speak Hindi or a mix of Hindi and English. An English-only receptionist excludes them, and almost no open-source voice agent handles Hinglish. Every part of the stack can already do it for free: Whisper transcribes Hindi, Gemini writes natural Hinglish, and Kokoro ships Hindi voices.

## What Changes

- A new `AGENT_LANGUAGE` setting, `en` (default) or `hi` for Hindi and Hinglish.
- With `hi`, Whisper transcribes in Hindi with a Hinglish vocabulary prompt, so English words such as "appointment" keep their Latin spelling.
- The agent replies in everyday Hinglish written in Devanagari, including English loanwords, because Kokoro's Hindi voice only pronounces Devanagari correctly.
- Kokoro switches to its Hindi phonemiser and a Hindi voice, unless `KOKORO_VOICE` is set.
- Appointment tools return slot times in spoken Hindi ("सुबह साढ़े दस बजे"), and the holding line becomes "एक मिनट।".
- English-only text expansion (currency, dates, units) is skipped for Hindi.
- Optional: with a `SARVAM_API_KEY`, Hindi uses Sarvam `saaras:v4` speech-to-text (codemix) and the `bulbul:v3` voice instead of Whisper and Kokoro. English is unchanged.

## Capabilities

### New Capabilities
- None.

### Modified Capabilities
- `voice-conversation`: Hinglish conversations.
- `provider-config`: `AGENT_LANGUAGE` setting.
- `appointment-tools`: spoken times in Hindi.

## Impact

- Code: `config.py`, `services.py`, `bot.py`, `speech.py`, `tools/appointments.py`, a new `language.py` and `prompts/hinglish.md`.
- New dependency: Pipecat's `sarvam` extra (`sarvamai`). New optional service: Sarvam, paid, used only for Hindi when a key is set.
