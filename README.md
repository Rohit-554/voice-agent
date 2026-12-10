<div align="center">

# voice-agent

**A real-time voice AI agent that runs on a laptop and costs nothing.**

Speak to it in your browser. It listens, knows when you have finished, looks things up with tools, and answers in a natural voice, and you can interrupt it mid-sentence. The included example is a clinic receptionist that answers questions and books appointments.

[![CI](https://github.com/Rohit-554/voice-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/Rohit-554/voice-agent/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Built with Pipecat](https://img.shields.io/badge/built%20with-Pipecat-6b5cff.svg)](https://github.com/pipecat-ai/pipecat)

![The agent in the browser, booking an appointment](docs/screenshots/playground.png)

</div>

## Contents

- [Why this exists](#why-this-exists)
- [Features](#features)
- [See it in action](#see-it-in-action)
- [Quick start](#quick-start)
- [How it works](#how-it-works)
- [Configuration](#configuration)
- [Free-tier limits and automatic backup](#free-tier-limits-and-automatic-backup)
- [GPU acceleration](#gpu-acceleration-optional-nvidia)
- [Performance](#performance)
- [Make it your own](#make-it-your-own)
- [Development](#development)
- [Roadmap](#roadmap)

## Why this exists

Most voice-agent stacks assume paid speech, LLM and voice APIs from day one. This one is built to be tried, learned from and adapted with **no money at all**: speech recognition and the LLM use free cloud tiers, and everything else runs on your own machine.

| Part | Runs on | Cost |
|---|---|---|
| Speech-to-text: Whisper large v3 turbo | Groq free tier | Free |
| LLM: Gemini 3.5 Flash Lite or GPT-OSS 120B | Gemini or Groq free tier | Free |
| Voice activity detection: Silero | Your CPU | Free |
| End-of-turn detection: smart-turn v3 | Your CPU | Free |
| Text-to-speech: Kokoro 82M | Your CPU or GPU | Free |
| Browser audio: SmallWebRTC | Your machine | Free |
| Bookings and transcripts: SQLite, JSON | Your disk | Free |

Developed and measured on a Ryzen 5 4600H laptop with 32 GB RAM and a GTX 1650. A GPU is optional.

## Features

- **Natural turn-taking.** Silero VAD plus the smart-turn model decide when you have actually finished speaking, so pauses mid-sentence do not trigger a reply. You can talk over the agent to interrupt it.
- **Tool use.** The LLM checks real availability and makes real bookings through plain Python functions backed by SQLite. Double bookings, past times and incomplete phone numbers are rejected.
- **Two LLM providers with automatic failover.** If the active provider hits a rate limit or goes down mid-call, the other one answers the same turn, typically within a second.
- **Speech that sounds spoken.** Markdown, LaTeX, brackets and stage directions are stripped before speech, and times come from the tools already written to be read aloud ("ten thirty AM").
- **Guard rails in code, not only in the prompt.** Every reply stops at its first question, so the agent never answers on the caller's behalf, and degenerate model output is never spoken.
- **Transcripts.** Every conversation, including tool calls, is written to `transcripts/` as JSON after each turn.
- **Latency logging.** The time from the end of your speech to the agent's first sound is printed for every turn.
- **Small and readable.** About 600 lines of Python with 71 tests; lint and tests run in CI.

## See it in action

A real call recorded on the reference laptop, with Gemini as the LLM and Kokoro on the GPU.

**Answering questions about the clinic**

![Agent listing the clinic's treatments](docs/screenshots/clinic-questions.png)

**Booking: one question at a time, with real availability**

![Agent offering times, then asking for name and phone number](docs/screenshots/booking.png)

**Confirming and booking through a tool call**

![Agent confirming the appointment after a successful function call](docs/screenshots/booked.png)

In the same call the agent also declined an off-topic question ("What's the capital of France?") and answered "What medicine should I take for a fever?" by offering a doctor's appointment instead of medical advice.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and a free [Groq API key](https://console.groq.com/keys). A free [Gemini API key](https://aistudio.google.com/apikey) is recommended as well.

```bash
git clone https://github.com/Rohit-554/voice-agent.git
cd voice-agent
cp .env.example .env        # paste GROQ_API_KEY (and GOOGLE_API_KEY) into .env
uv sync
uv run voice-agent
```

Open **http://localhost:7860**, click **Connect**, allow the microphone and say hello.

The first connection downloads the Kokoro voice model (about 300 MB) and the turn-detection model, so give it a minute. Later starts are fast.

## How it works

```mermaid
flowchart LR
    mic([Microphone]) --> webrtc[SmallWebRTC<br/>browser audio]
    webrtc --> vad[Silero VAD +<br/>smart-turn]
    vad --> stt[Groq Whisper<br/>speech-to-text]
    stt --> llm{{LLM switcher}}
    llm -->|primary| gemini[Gemini 3.5<br/>Flash Lite]
    llm -.->|on rate limit<br/>or outage| groq[Groq<br/>GPT-OSS 120B]
    llm <--> tools[(Tools<br/>SQLite)]
    llm --> guard[Stop at first<br/>question]
    guard --> tts[Kokoro TTS<br/>local]
    tts --> speaker([Speaker])

    classDef cloud fill:#e8f0fe,stroke:#4c6ef5,color:#1a1a1a;
    classDef local fill:#e6fcf5,stroke:#12b886,color:#1a1a1a;
    class stt,gemini,groq cloud;
    class webrtc,vad,tools,guard,tts local;
```

Blue runs on free cloud tiers; green runs on your machine.

```
src/voice_agent/
├── bot.py                 pipeline assembly and entry point
├── config.py              settings from .env, validated at startup
├── services.py            builds the STT, LLM and TTS services
├── failover.py            switches LLM on rate limits and outages, then switches back
├── guard.py               ends each reply at its first question
├── speech.py              cleans text before it is spoken
├── transcript.py          saves each conversation to transcripts/
├── prompts/system.md      the agent's instructions and clinic details
└── tools/appointments.py  example tools: list open slots, book an appointment
```

Planning and design decisions are recorded as [OpenSpec](https://github.com/Fission-AI/OpenSpec) changes in [`openspec/changes`](openspec/changes).

## Configuration

All settings live in `.env`. See [`.env.example`](.env.example) for the full list.

| Variable | Default | What it does |
|---|---|---|
| `GROQ_API_KEY` | required | Speech-to-text, and the Groq LLM |
| `LLM_PROVIDER` | `groq` | Main LLM: `groq` or `gemini`. The other becomes the backup when its key is set |
| `GOOGLE_API_KEY` | | Gemini key. Required for `LLM_PROVIDER=gemini`; otherwise enables Gemini as the backup |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Override the Gemini model |
| `GROQ_LLM_MODEL`, `GROQ_STT_MODEL` | Pipecat defaults | Override Groq model names |
| `GROQ_REASONING_EFFORT` | `low` | `low`, `medium`, `high`, or `off` for models without reasoning |
| `KOKORO_VOICE` | `af_heart` | Any [Kokoro voice](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) |
| `KOKORO_SPEED` | `1.0` | 0.5 to 2.0 |
| `KOKORO_DEVICE` | `auto` | `auto`, `cpu` or `cuda`; see [GPU acceleration](#gpu-acceleration-optional-nvidia) |
| `CLINIC_NAME` | `Sunrise Clinic` | Used in the example prompt |
| `DATA_DIR` | `.` | Where `appointments.db` and `transcripts/` are written |

**Which LLM should be primary?** Gemini 3.5 Flash Lite followed the booking flow without a mistake in testing and is the recommended choice (`LLM_PROVIDER=gemini`). Groq's GPT-OSS 120B is about half a second faster per reply but sometimes writes past its own question; the stop-at-first-question guard covers this, so it is a reasonable choice when speed matters most.

## Free-tier limits and automatic backup

Groq's free tier allows about 8,000 tokens a minute for GPT-OSS 120B, and each reply sends roughly 1,000, so a fast conversation can hit the limit. Gemini's free tier occasionally returns "high demand" errors.

With both keys set, the agent handles either case on its own:

1. The active LLM reports a rate limit, quota, server or connection error.
2. The agent switches to the other provider and answers **the same turn** there, skipping the client library's retry delay.
3. After 60 seconds it returns to the primary provider.

Each switch is logged as `LLM switched to ...`. Pipecat's built-in failover only reacts to permanent errors such as a bad API key; [`failover.py`](src/voice_agent/failover.py) extends it.

## GPU acceleration (optional, NVIDIA)

Kokoro on a laptop CPU takes around 2 seconds per sentence, which makes replies feel slow. On even a small NVIDIA GPU it takes about 0.3 seconds.

| Kokoro, short sentence | Ryzen 5 4600H (CPU) | GTX 1650, 4 GB (GPU) |
|---|---|---|
| Time to synthesise | ~2.4 s | ~0.3 s |

You need NVIDIA driver 570 or newer. No CUDA toolkit install is needed; the libraries come from pip.

```bash
uv sync
uv pip install --reinstall-package onnxruntime-gpu -r requirements-gpu.txt
uv run voice-agent      # logs "Loading Kokoro TTS on GPU"
```

`KOKORO_DEVICE=auto` (the default) uses the GPU when one is available. Set `cpu` to force the CPU.

Running `uv sync` again removes the GPU build, so repeat the `uv pip install` line afterwards. `uv run` leaves it in place.

## Performance

Measured on the reference laptop with Kokoro on the GPU. Response latency is the time from the end of the caller's speech to the agent's first sound, as logged by the agent.

| | Gemini 3.5 Flash Lite | Groq GPT-OSS 120B |
|---|---|---|
| LLM first token, median | ~0.76 s | ~0.26 s |
| Response latency in a live call | median ~2.4 s | ~1.9 to 2.3 s |
| Booking-flow replay, clean replies | 12 / 12 | 12 / 12 with the guard, 4 / 12 without |

Turns that call a tool play a short "One moment." while the tool runs.

## Make it your own

1. **Change who the agent is.** Edit [`prompts/system.md`](src/voice_agent/prompts/system.md). The "Clinic information" section is the only part most clinics need to touch.
2. **Add your own tools.** Replace [`tools/appointments.py`](src/voice_agent/tools/appointments.py). A tool is an async function taking `params` plus typed arguments, with a docstring that describes it; Pipecat turns the docstring into the schema the LLM sees. Return results with `await params.result_callback({...})`.
3. **Register them** in [`bot.py`](src/voice_agent/bot.py), where `make_tools(store)` is passed to `LLMContext`.
4. **Pick a voice.** Set `KOKORO_VOICE` to any of Kokoro's voices.

## Development

```bash
uv sync
uv run pytest
uv run ruff check
uv run ruff format --check
```

CI runs the same checks on every push. See [CONTRIBUTING.md](CONTRIBUTING.md) for commit conventions and how changes are planned with OpenSpec.

## Roadmap

- Hindi and other Indian languages via Sarvam
- Phone calls through Twilio, Exotel or SIP
- A fully local mode for machines with a larger GPU
- An evaluation script that replays recorded conversations against the prompt

## Acknowledgements

Built on [Pipecat](https://github.com/pipecat-ai/pipecat), with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), [Silero VAD](https://github.com/snakers4/silero-vad), and the free tiers of [Groq](https://groq.com) and [Google AI Studio](https://aistudio.google.com).

## License

[MIT](LICENSE)
