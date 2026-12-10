# voice-agent

A voice AI agent you can run for **₹0 / $0**, on an ordinary laptop.

Talk to it in your browser. It listens, decides when you've finished speaking, thinks, and talks back, and you can interrupt it mid-sentence. The included example is a clinic receptionist that checks open slots and books appointments.

Only speech-to-text and the LLM go to the cloud, on **free tiers**. Everything else runs on your machine:

| Part | Runs on | Cost |
|---|---|---|
| Speech-to-text: Whisper large v3 turbo | Groq free tier | Free |
| LLM | Groq free tier, or Gemini free tier | Free |
| Voice activity detection: Silero | Your CPU | Free |
| End-of-turn detection: smart-turn v3 | Your CPU | Free |
| Text-to-speech: Kokoro | Your CPU | Free |
| Browser audio: SmallWebRTC | Your machine | Free |
| Bookings and transcripts: SQLite, JSON | Your disk | Free |

Built on [Pipecat](https://github.com/pipecat-ai/pipecat). Developed on a Ryzen 5 laptop with 32 GB RAM and a GTX 1650; no GPU is required.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/Rohit-554/voice-agent.git
cd voice-agent
cp .env.example .env        # then paste your GROQ_API_KEY into .env
uv sync
uv run voice-agent
```

Open http://localhost:7860, click **Connect**, allow the microphone and say hello.

The first connection downloads the Kokoro voice model (about 300 MB) and the turn-detection model, so give it a minute. Later starts are fast.

## Configuration

All settings live in `.env`. See [`.env.example`](.env.example) for the full list.

| Variable | Default | What it does |
|---|---|---|
| `GROQ_API_KEY` | required | Speech-to-text, and the LLM when `LLM_PROVIDER=groq` |
| `LLM_PROVIDER` | `groq` | `groq` or `gemini` |
| `GOOGLE_API_KEY` | | Required when `LLM_PROVIDER=gemini`; otherwise enables Gemini as automatic backup ([free key](https://aistudio.google.com/apikey)) |
| `GROQ_LLM_MODEL`, `GROQ_STT_MODEL` | Pipecat defaults | Override Groq model names |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Override the Gemini model |
| `GROQ_REASONING_EFFORT` | `low` | `low`, `medium`, `high`, or `off` for models without reasoning |
| `KOKORO_VOICE` | `af_heart` | Any [Kokoro voice](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) |
| `KOKORO_SPEED` | `1.0` | 0.5 to 2.0 |
| `KOKORO_DEVICE` | `auto` | `auto`, `cpu` or `cuda`; see [GPU acceleration](#gpu-acceleration-optional-nvidia) |
| `CLINIC_NAME` | `Sunrise Clinic` | Used in the example prompt |
| `DATA_DIR` | `.` | Where `appointments.db` and `transcripts/` are written |

### Free-tier limits and automatic backup

Groq's free tier allows about 8,000 tokens a minute for `gpt-oss-120b`, and each reply sends roughly 1,000. A fast conversation can hit that. Add a free `GOOGLE_API_KEY` and the agent switches to Gemini (`gemini-3.5-flash-lite`) the moment Groq reports a rate limit, quota, server or connection error, answers the same turn there, and returns to Groq after 60 seconds. The log shows `LLM switched to ...` each time.

| LLM, first word | Groq `gpt-oss-120b` (low reasoning) | Gemini `gemini-3.5-flash-lite` |
|---|---|---|
| Median | ~0.26 s | ~0.76 s |

Set `LLM_PROVIDER=gemini` to make Gemini the main LLM with Groq as the backup. It is about half a second slower but followed the booking flow more reliably in testing: `gpt-oss-120b` sometimes writes past its own question and answers for the caller, so the agent always stops a reply at its first question.

## GPU acceleration (optional, NVIDIA)

Kokoro on a laptop CPU takes around 2 seconds per sentence, which makes replies feel slow. On even a small NVIDIA GPU it takes about 0.3 seconds.

| Kokoro, short sentence | Ryzen 5 4600H (CPU) | GTX 1650, 4 GB (GPU) |
|---|---|---|
| Time to synthesise | ~2.4 s | ~0.3 s |

You need an NVIDIA driver 570 or newer. No CUDA toolkit install is needed; the libraries come from pip.

```bash
uv sync
uv pip install --reinstall-package onnxruntime-gpu -r requirements-gpu.txt
uv run voice-agent      # logs "Loading Kokoro TTS on GPU"
```

`KOKORO_DEVICE=auto` (the default) uses the GPU when it is available. Set `cpu` to force the CPU.

Running `uv sync` again removes the GPU build, so repeat the `uv pip install` line afterwards. `uv run` leaves it in place.

## How it works

```
mic ─► SmallWebRTC ─► Groq Whisper ─► turn detection ─► LLM (+ tools) ─► Kokoro ─► speaker
                       (cloud)        Silero + smart-turn  (cloud)       (local)
```

```
src/voice_agent/
  bot.py               pipeline and entry point
  config.py            settings from .env, validated at startup
  services.py          builds STT, LLM and TTS
  prompts/system.md    the agent's instructions
  tools/appointments.py  example tools backed by SQLite
  transcript.py        saves each conversation to transcripts/
```

Each turn's response latency (end of your speech to start of the agent's voice) is printed in the console.

## Make it your own

1. Edit `src/voice_agent/prompts/system.md` to change who the agent is.
2. Replace `src/voice_agent/tools/appointments.py` with your own tools. A tool is an async function taking `params` plus typed arguments, with a docstring that describes it; Pipecat turns the docstring into the schema the LLM sees. Return results with `await params.result_callback({...})`.
3. Register your tools in `bot.py` where `make_tools(store)` is passed to `LLMContext`.

## Roadmap

Planned work is tracked as [OpenSpec](https://github.com/Fission-AI/OpenSpec) changes in [`openspec/changes`](openspec/changes).

- Hindi and other Indian languages via Sarvam
- Phone calls (Twilio, Exotel, SIP)
- A fully local mode for machines with a bigger GPU

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE)
