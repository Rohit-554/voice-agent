<div align="center">

# voice-agent

**A real-time voice AI agent that runs on a laptop and costs nothing.**

Speak to it in your browser, in English or in Hindi and Hinglish. It listens, knows when you have finished, looks things up with tools, and answers in a natural voice, and you can interrupt it mid-sentence. The included example is a clinic receptionist that answers questions and books appointments.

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
- [Indian languages: Hindi and Hinglish](#indian-languages-hindi-and-hinglish)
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
| Optional, Hindi only: Sarvam speech-to-text and voice | Sarvam API | Paid, with sign-up credits |

Developed and measured on a Ryzen 5 4600H laptop with 32 GB RAM and a GTX 1650. A GPU is optional.

## Features

- **Indian languages.** One setting switches speech recognition, the LLM's replies, spoken times and the voice to Hindi and Hinglish. Add a Sarvam key for natural Indian voices and speech recognition built for code-mixed speech.
- **Natural turn-taking.** Silero VAD plus the smart-turn model decide when you have actually finished speaking, so pauses mid-sentence do not trigger a reply. You can talk over the agent to interrupt it.
- **Tool use.** The LLM checks real availability and makes real bookings through plain Python functions backed by SQLite. Double bookings, past times and incomplete phone numbers are rejected.
- **Two LLM providers with automatic failover.** If the active provider hits a rate limit or goes down mid-call, the other one answers the same turn, typically within a second.
- **Speech that sounds spoken.** Markdown, LaTeX, brackets and stage directions are stripped before speech, and times come from the tools already written to be read aloud ("ten thirty AM").
- **Guard rails in code, not only in the prompt.** Every reply stops at its first question, so the agent never answers on the caller's behalf, and degenerate model output is never spoken.
- **Transcripts.** Every conversation, including tool calls, is written to `transcripts/` as JSON after each turn.
- **Latency logging.** The time from the end of your speech to the agent's first sound is printed for every turn.
- **Small and readable.** About 900 lines of Python with 91 tests; lint and tests run in CI.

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
| `AGENT_LANGUAGE` | `en` | `en` for English, `hi` for Hindi and Hinglish; see [Indian languages](#indian-languages-hindi-and-hinglish) |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Override the Gemini model |
| `GROQ_LLM_MODEL`, `GROQ_STT_MODEL` | Pipecat defaults | Override Groq model names |
| `GROQ_REASONING_EFFORT` | `low` | `low`, `medium`, `high`, or `off` for models without reasoning |
| `SARVAM_API_KEY` | | Optional. With `AGENT_LANGUAGE=hi`, Sarvam does speech-to-text and the voice; see [Indian languages](#indian-languages-hindi-and-hinglish) |
| `SARVAM_VOICE` | `priya` | A Sarvam bulbul:v3 speaker |
| `KOKORO_VOICE` | `af_heart`, or `hf_alpha` for Hindi | Any [Kokoro voice](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) |
| `KOKORO_SPEED` | `1.0` | 0.5 to 2.0; also sets the Sarvam voice's pace |
| `KOKORO_DEVICE` | `auto` | `auto`, `cpu` or `cuda`; see [GPU acceleration](#gpu-acceleration-optional-nvidia) |
| `CLINIC_NAME` | `Sunrise Clinic` | Used in the example prompt |
| `DATA_DIR` | `.` | Where `appointments.db` and `transcripts/` are written |

**Which LLM should be primary?** Gemini 3.5 Flash Lite followed the booking flow without a mistake in testing and is the recommended choice (`LLM_PROVIDER=gemini`). Groq's GPT-OSS 120B is about half a second faster per reply but sometimes writes past its own question; the stop-at-first-question guard covers this, so it is a reasonable choice when speed matters most.

## Indian languages: Hindi and Hinglish

Set `AGENT_LANGUAGE=hi` and the agent talks the way a receptionist in North India would: Hindi sentences with everyday English words such as appointment, doctor and slot.

A real Hinglish call on the reference laptop, with Gemini as the LLM and Sarvam for listening and speaking:

**Listing treatments, then offering times read aloud in Hindi**

![Agent answering in Hindi and offering शाम चार बजे and शाम साढ़े चार बजे](docs/screenshots/hinglish-treatments.png)

**Confirming and booking through a tool call**

![Agent confirming the booking in Hindi after a successful function call](docs/screenshots/hinglish-booked.png)

```text
Caller:  आप कौन से treatments offer करते हो?
Agent:   हम जनरल चेक-अप, बुखार और सर्दी, डायबिटीज और ब्लड प्रेशर फ़ॉलो-अप, वैक्सीनेशन और हेल्थ सर्टिफ़िकेट की सुविधा देते हैं।
Caller:  मुझे कल का appointment चाहिए।
Agent:   कल सुबह नौ बजे, सुबह साढ़े नौ बजे और सुबह साढ़े दस बजे के स्लॉट खाली हैं। आपको कौन सा समय ठीक रहेगा?
```

What changes with `hi`:

- **Listening:** Whisper transcribes in Hindi with a Hinglish prompt, so English words keep their English spelling for the LLM.
- **Replies:** the LLM writes Hinglish in Devanagari, English words included (अपॉइंटमेंट), because Kokoro's Hindi voice only pronounces Devanagari reliably. Words that slip into another script, such as Cyrillic, are dropped before speech.
- **Times:** the booking tool returns them in spoken Hindi, with the right words for half hours: सुबह साढ़े दस बजे, दोपहर डेढ़ बजे, दोपहर ढाई बजे.
- **Voice:** Kokoro's Hindi voice `hf_alpha` (also `hf_beta`, `hm_omega`, `hm_psi`), or Sarvam's voices if you add a key.

### Natural Indian voices with Sarvam (optional, recommended for Hindi)

Kokoro's Hindi voice is free and runs locally, but it sounds synthetic. [Sarvam](https://www.sarvam.ai) builds speech models for Indian languages. Add a `SARVAM_API_KEY` and, for Hindi only, the agent switches to:

- **Speech-to-text:** Sarvam `saaras:v4` in codemix mode, which writes Hindi in Devanagari and English words in Latin script.
- **Voice:** Sarvam `bulbul:v3` over a streaming connection, with natural Indian voices. Pick one with `SARVAM_VOICE`.

English conversations keep Whisper and Kokoro either way. Sarvam is a paid API with sign-up credits, so this is the one part of the project that is not free; without a key, Hindi runs on the free stack.

Measured in the live Hinglish call above:

| | Sarvam |
|---|---|
| Speech-to-text, per utterance | ~0.45 to 0.65 s |
| Voice, time to first audio (streaming) | ~0.2 s |
| Response latency, median of 11 turns | ~2.1 s |

Most of the remaining latency is the LLM. Sarvam keeps spoken digits as words ("नौ आठ सात") where Whisper writes numerals; the LLM handles both.

Gemini handled Hinglish well in testing (30 of 30 test replies correct); Groq's GPT-OSS sometimes mixed in Latin script and misread times, so use `LLM_PROVIDER=gemini` for Hindi.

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

- More Indian languages, such as Tamil, Telugu and Bengali. Sarvam's models already cover them; each needs a prompt addendum and spoken-time rules like [`language.py`](src/voice_agent/language.py)
- Phone calls through Twilio, Exotel or SIP
- A fully local mode for machines with a larger GPU
- An evaluation script that replays recorded conversations against the prompt

## Acknowledgements

Built on [Pipecat](https://github.com/pipecat-ai/pipecat), with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), [Silero VAD](https://github.com/snakers4/silero-vad), and the free tiers of [Groq](https://groq.com) and [Google AI Studio](https://aistudio.google.com).

## License

[MIT](LICENSE)
