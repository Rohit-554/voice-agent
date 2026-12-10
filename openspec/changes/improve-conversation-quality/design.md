# Design

## Context

See proposal.md. Findings come from the 2026-12-10 server log; latency per reply was 1.4-4.5 s.

## Decisions

**Inject `now` into the store.** `AppointmentStore` takes a `now()` callable instead of `today()`, so "past" means past the current minute and tests can fix the clock.

**Spoken times generated in code, not by the LLM.** Hours and half hours map to words ("nine thirty AM"); the LLM is told to quote them verbatim. This removes the invented times without a bigger model.

**Speech cleaning as a Pipecat text transform.** A local `strip_unspeakable` transform removes LaTeX delimiters and commands plus bracketed and parenthetical asides, then Pipecat's `VoiceFormatter` strips markdown, URLs and spaces out phone digits. Transforms run on each sentence before TTS, so the context the LLM sees is unchanged. Alternative considered: prompt rules only; rejected because the LaTeX reply broke an existing prompt rule.

**Prompt rules for names, numbers and off-topic.** These are behaviour, not code. The clinic information section lives in the same prompt file so forks edit one place.

**`reasoning_effort=low` for Groq, configurable.** `GROQ_REASONING_EFFORT` defaults to `low` and can be emptied for non-reasoning models, which reject the parameter.

**Holding line via `on_function_calls_started`.** Queues a `TTSSpeakFrame("One moment.")`, as in Pipecat's function-calling examples.

**Whisper prompt.** A short domain prompt ("Sunrise Clinic appointment booking. Names, dates, times, phone numbers.") biases transcription toward the domain.

**Transcript rewritten on every entry.** Files are small; rewriting the whole JSON each time keeps it valid at any moment.

## Risks / Trade-offs

- [Stripping parentheses removes rare legitimate asides] → Prompt already forbids them; losing one is better than speaking stage directions.
- [Low reasoning may weaken tool use] → Booking flow re-tested live; the setting is one env var to revert.
- [Turn detection still ends turns on long pauses inside numbers] → Prompt makes the agent answer only "go on"; tuning the turn model is left for later.
