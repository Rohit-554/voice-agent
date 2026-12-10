# Tasks

## 1. Appointment tools

- [x] 1.1 Replace `today()` with `now()` in the store; hide and reject slots at or before now; verify with unit tests for earlier-today, later-today and booking a passed slot
- [x] 1.2 Return `{time, spoken}` per slot; verify with a unit test that 09:30 is "nine thirty AM" and 13:00 is "one PM"

## 2. Speech output

- [x] 2.1 Add the `strip_unspeakable` transform and register it with `VoiceFormatter` on Kokoro; verify with unit tests for LaTeX, brackets, parentheses and markdown

## 3. Prompt and models

- [x] 3.1 Rewrite the prompt with current time, clinic information and rules for names, numbers, off-topic and format; verify with a unit test that time and clinic info are rendered
- [x] 3.2 Add `GROQ_REASONING_EFFORT` (default low) and a Whisper domain prompt; verify services build with both in a unit test
- [ ] 3.3 Speak a holding line when a tool call starts; verify in a live booking

## 4. Transcripts

- [x] 4.1 Save the transcript after every entry; verify with a unit test that the file exists after the first user turn

## 5. LLM backup

- [x] 5.1 Fail over to Gemini lite on rate-limit, quota, server and connectivity errors, retry the turn, return after 60 s; verify with strategy unit tests and an end-to-end run against a stub returning HTTP 429

## 6. Runaway replies

- [x] 6.1 Stop each reply at its first question (code guard), ask for one booking detail per reply, reject phone numbers under ten digits; verify with a replay of the 2026-12-10 14:58 booking (Groq 4/12 to 12/12 clean, Gemini lite 12/12)

## 7. Verification

- [ ] 7.1 Repeat the 2026-12-10 script live (treatments question, off-topic maths, booking with a phone number in pieces) and confirm each flaw is gone in the transcript and log
