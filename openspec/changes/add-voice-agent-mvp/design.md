# Design

## Context

Greenfield project. See proposal.md for motivation. Built on Pipecat 1.18, whose default
user-turn strategies already combine Silero VAD with the local smart-turn v3 model, and whose
development runner serves a prebuilt browser client over SmallWebRTC. The reference machine
(GTX 1650, 4 GB VRAM) is too small for a responsive local LLM, so only STT and the LLM leave
the machine.

## Goals / Non-Goals

**Goals:**
- One command to start, one browser tab to talk: `uv run voice-agent`.
- Every component free: free-tier cloud APIs for STT and LLM, everything else local.
- Code that is easy to fork: swap the system prompt and tools without touching the pipeline.

**Non-Goals:**
- Phone calls (Twilio, Exotel, SIP). The runner supports them; enabling and documenting them is a later change.
- Hindi and other Indic languages (Sarvam). Planned as a follow-up change.
- Multi-user hosting, authentication or a hosted demo.
- A local LLM path.

## Decisions

**Pipecat over LiveKit Agents or Dograh.** Pipecat's SmallWebRTC transport needs no media
server, so testing costs nothing; it has first-party Groq, Gemini and Kokoro services. LiveKit
needs a server or its cloud quota; Dograh is a complete platform rather than a library to build on.

**Groq for STT (`whisper-large-v3-turbo`) and LLM by default; Gemini as the alternative LLM.**
Groq is fast and has a free tier for both; Gemini gives a second free LLM when Groq's rate limits
are hit. Selection is an env var (`LLM_PROVIDER=groq|gemini`), not automatic failover, to keep
behaviour predictable. Default Groq LLM model is set in config, not hard-coded in the pipeline,
because free-tier model availability changes.

**Kokoro TTS on CPU.** Free cloud TTS tiers are the first to run out in voice apps. Kokoro
(82M, ONNX) runs on CPU, downloads its model on first use and sounds natural in English.

**Optional Kokoro on GPU via the CUDA 12 build of ONNX Runtime.** Measured on the reference
laptop, CPU Kokoro needs ~2.4 s for a short sentence; the GTX 1650 needs ~0.3 s after a one-time
~2 s warm-up. `onnxruntime-gpu` 1.27+ targets CUDA 13, which needs NVIDIA drivers 580+, so the GPU
extra pins 1.26.0 with CUDA 12.8 and cuDNN 9.10 pip wheels (cuDNN 9.29 fails on driver 572). The
CPU `onnxruntime` is pinned to the same 1.26.0 so the GPU build overlays it with identical Python
files. It is installed with `uv pip` rather than as a project extra because both distributions
own the `onnxruntime` module; `uv run` keeps the overlay, a full `uv sync` removes it.
`KOKORO_DEVICE=auto|cpu|cuda` selects the provider through kokoro-onnx's `ONNX_PROVIDER`.

**Pipecat's default turn strategies (Silero VAD + local smart-turn v3).** Already local and
tuned; no custom turn logic in v1.

**Package layout** (`src/voice_agent/`):
- `config.py` – reads env into a frozen settings object, validates keys, knows signup URLs.
- `services.py` – builds STT, LLM and TTS from settings.
- `tools/appointments.py` – SQLite store plus the two LLM tool functions.
- `transcript.py` – collects turns and tool calls via aggregator events, writes JSON on disconnect.
- `prompts/system.md` – the receptionist prompt, loaded at startup.
- `bot.py` – pipeline assembly and the `bot(runner_args)` entry point; `main()` delegates to Pipecat's runner restricted to WebRTC.

**SQLite via the standard library.** No ORM or server; clinic hours and slot length are
constants in the tools module. Booking uses a UNIQUE constraint on the slot so a double booking
fails atomically.

**Transcripts as JSON files** under `transcripts/`, one per session, named by UTC timestamp.

**Latency** comes from Pipecat's metrics (`enable_metrics=True`) plus a small observer that logs
user-stopped-speaking → bot-started-speaking per turn.

## Risks / Trade-offs

- [Free-tier rate limits on Groq] → Gemini switch documented; README states the limits may change.
- [Kokoro first-run download (~300 MB) looks like a hang] → log a clear message before it starts.
- [CPU TTS adds latency on slower machines] → measure on the reference laptop; Kokoro speed is configurable.
- [Model names on free tiers get retired] → model names are env-configurable with defaults in one place.
- [The tool's dates depend on the LLM resolving "tomorrow"] → the system prompt includes today's date.

## Migration Plan

None; first release.
