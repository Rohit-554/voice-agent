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

**LLM failover through Pipecat's `LLMSwitcher`.** Groq's free tier is 8,000 tokens a minute
for `gpt-oss-120b`, and each request is ~1,000 tokens, so a live call can hit 429. Pipecat's
built-in failover only fires on permanent errors (auth, invalid request), so `FailoverOnLimits`
also switches on rate-limit, quota, server and connectivity errors, `enable_failover` re-runs the
failed turn on the backup and switches back after 60 s. The OpenAI SDK's own retries honour
`Retry-After` and delayed failover to ~10 s in testing, so Groq is built with `max_retries=0`
when a backup exists. The worker uses `ProcessorUnusablePolicy.CONTINUE` in that case so an
unusable primary does not end the call. Gemini model: `gemini-3.5-flash-lite`, the lightest
model that passed all 11 prompt checks (`gemini-3.1-flash-lite` returned 503s, `2.5` 404).
Verified with a stub returning HTTP 429: reply from Gemini 0.8 s after the turn started, one
request to the stub, switch back after the cool-down.

## Risks / Trade-offs

- [Stripping parentheses removes rare legitimate asides] → Prompt already forbids them; losing one is better than speaking stage directions.
- [Low reasoning may weaken tool use] → Booking flow re-tested live; the setting is one env var to revert.
- [Turn detection still ends turns on long pauses inside numbers] → Prompt makes the agent answer only "go on"; tuning the turn model is left for later.
