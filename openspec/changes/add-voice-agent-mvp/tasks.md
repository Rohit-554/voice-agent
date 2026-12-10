# Tasks

## 1. Project setup

- [x] 1.1 Create the uv project with the `src/voice_agent` package, Pipecat extras, dev tools (pytest, ruff) and a `voice-agent` script entry; verify `uv run python -c "import voice_agent"` succeeds
- [x] 1.2 Add `.env.example` listing every variable name with comments and no values; verify `git check-ignore .env` reports it ignored

## 2. Configuration

- [x] 2.1 Implement `config.py` (env loading, provider selection, validation with signup URLs, no key values in messages); verify with unit tests for default provider, gemini selection, missing key and unknown provider

## 3. Appointment tools

- [x] 3.1 Implement the SQLite store (auto-create, clinic hours, open slots, atomic booking); verify with unit tests for open slots, closed day, double booking and persistence across connections
- [x] 3.2 Wrap the store as LLM tool functions with docstrings the LLM can read; verify with unit tests calling the functions with a fake result callback

## 4. Voice pipeline

- [x] 4.1 Implement `services.py` and the receptionist prompt in `prompts/system.md` (speakable style, today's date, confirm before booking); verify services build for both providers in a unit test
- [x] 4.2 Implement `bot.py` with the pipeline, greeting on connect, tools registered and latency logging; verify `uv run voice-agent` serves the page and a spoken conversation books a slot
- [x] 4.3 Add optional GPU Kokoro (`KOKORO_DEVICE`, pinned CUDA 12 runtime in `requirements-gpu.txt`); verify with unit tests for provider selection and a benchmark showing GPU synthesis under 0.5 s per short sentence

## 5. Transcripts

- [ ] 5.1 Implement `transcript.py` and hook it to the aggregators; verify with a unit test that turns and tool calls are written in order, and by finding a file in `transcripts/` after a live session

## 6. Open-source readiness

- [x] 6.1 Write README (what it is, free keys to get, quick start, architecture, how to swap tools), LICENSE (MIT) and CONTRIBUTING; verify the quick start works from a fresh clone
- [x] 6.2 Add a GitHub Actions workflow running ruff and pytest; verify it passes locally with `uv run ruff check` and `uv run pytest`
