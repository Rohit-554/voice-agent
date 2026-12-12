# Design

## Context

Measured on 2026-12-12 by synthesising speech with Kokoro and transcribing it with Groq Whisper:

| Text given to Kokoro (voice `hf_alpha`) | Round trip through Whisper |
|---|---|
| Devanagari, language `hi` | Almost word for word |
| Romanized Hinglish, language `hi` | Garbled |
| Romanized Hinglish, language `en-us` | Garbled |

Whisper with language `hi` and a short Hinglish prompt returns mixed script, for example "Sunrise Clinic में आपका स्वागत है … appointment बुक", which the LLM understands well. Without the prompt it returns pure Devanagari.

## Decisions

**Devanagari output.** The LLM writes Hinglish entirely in Devanagari, English loanwords included (अपॉइंटमेंट, डॉक्टर). Romanized text cannot be pronounced by the Hindi voice, and an English voice mispronounces Hindi words.

**One language profile.** `language.py` holds everything that varies by language: Whisper language and prompt, Kokoro language and default voice, the holding line and the spoken-time function. The rest of the code asks the profile instead of branching on the language.

**One prompt plus an addendum.** The booking and scope rules stay in `system.md`. For Hindi, `hinglish.md` is appended with the language rules, so the rules cannot drift apart between languages.

**Times in spoken Hindi from the tool.** Hindi uses special words for half hours (डेढ़ for 1:30, ढाई for 2:30, साढ़े otherwise) and a period of day instead of AM/PM. The tool produces these so the model only quotes them.

**Sentence splitting.** Pipecat's sentence splitter already ends sentences at "।", so Hindi replies still stream sentence by sentence to the voice.

## Risks / Trade-offs

- Kokoro's Hindi voices are less natural than its English ones.
- Callers who switch fully to English still get Hinglish replies. A per-turn language switch would need two voices and is left for later.
