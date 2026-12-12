# Tasks

## 1. Configuration

- [x] 1.1 Add `AGENT_LANGUAGE` (`en`, `hi`) with a per-language default Kokoro voice; verify with config unit tests

## 2. Language profile

- [x] 2.1 Add `language.py` with Whisper, Kokoro, holding-line and spoken-time settings per language; verify Hindi times with unit tests for 09:00, 10:30, 13:30, 14:30 and 16:00
- [x] 2.2 Use the profile in STT, TTS, tools, speech transforms and the holding line; verify with unit tests that `hi` sets Whisper and Kokoro to Hindi

## 3. Prompt

- [x] 3.1 Add `prompts/hinglish.md`, appended for `hi`; verify with a prompt eval on Gemini that replies are Devanagari Hinglish and keep the booking and scope rules (30/30; Groq 17/20)

## 4. Sarvam for Hindi

- [x] 4.1 With `SARVAM_API_KEY` and `AGENT_LANGUAGE=hi`, use Sarvam `saaras:v4` codemix and `bulbul:v3`; verify with unit tests that English and keyless Hindi keep Whisper and Kokoro
- [ ] 4.2 Compare Sarvam and Whisper/Kokoro on a Hinglish round trip: transcript accuracy and time to first audio

## 5. Verification

- [ ] 5.1 Live call in Hinglish: ask about treatments, book an appointment, give the phone number in parts
