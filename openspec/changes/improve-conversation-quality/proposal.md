# Proposal

## Why

The first live test (2026-12-10) booked an appointment that had already passed, greeted with "Good morning" in the afternoon, invented slot times, took a misheard "my" as a patient called "Mia", cut the caller off mid phone number, read LaTeX and stage directions aloud, answered an off-topic maths question while refusing others, and lost the transcript because the session never ended cleanly. These make the agent unusable as a demo.

## What Changes

- Never offer or book a slot earlier than the current time.
- Tools return slot times in spoken form alongside the machine form, so the agent quotes rather than paraphrases.
- The prompt carries the current time, a short editable clinic information section, and explicit rules for names, phone numbers, off-topic requests and output format.
- Everything sent to the voice is cleaned: markdown, LaTeX, bracketed or parenthetical asides, and phone numbers read digit by digit.
- Whisper gets a vocabulary hint for the clinic domain.
- The Groq reasoning model runs at low reasoning effort, and the agent says a short holding line while a tool runs.
- The transcript file is rewritten after every turn instead of only on disconnect.
- With a Gemini key set, Groq rate limits and outages fail over to `gemini-3.5-flash-lite` for the same turn, returning to Groq after a cool-down.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `appointment-tools`: adds rules for past times and spoken slot times.
- `voice-conversation`: adds time-aware greeting, speech-safe output, detail collection, off-topic handling, clinic information and tool-call holding lines.
- `call-transcripts`: transcript saved after every turn.
- `provider-config`: automatic backup LLM.

## Impact

`tools/appointments.py`, `prompts/system.md`, `services.py`, `bot.py`, `transcript.py`, `config.py`, new `speech.py` text transform, tests for each.
