"""Settings read from the environment, validated before the server starts."""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

LLM_PROVIDERS = ("groq", "gemini")
KOKORO_DEVICES = ("auto", "cpu", "cuda")
# "hi" is Hindi and Hinglish.
AGENT_LANGUAGES = ("en", "hi")
DEFAULT_VOICES = {"en": "af_heart", "hi": "hf_alpha"}
REASONING_EFFORTS = ("low", "medium", "high", "none", "default", "off")

SIGNUP_URLS = {
    "GROQ_API_KEY": "https://console.groq.com/keys",
    "GOOGLE_API_KEY": "https://aistudio.google.com/apikey",
    "SARVAM_API_KEY": "https://dashboard.sarvam.ai",
}


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    llm_provider: str
    google_api_key: str | None
    groq_llm_model: str | None
    groq_stt_model: str | None
    groq_reasoning_effort: str | None
    gemini_model: str | None
    agent_language: str
    kokoro_voice: str
    kokoro_speed: float
    kokoro_device: str
    # Optional. With AGENT_LANGUAGE=hi, Sarvam does speech-to-text and the voice.
    sarvam_api_key: str | None
    sarvam_voice: str
    clinic_name: str
    data_dir: Path

    @property
    def uses_sarvam(self) -> bool:
        return self.agent_language == "hi" and self.sarvam_api_key is not None

    @property
    def db_path(self) -> Path:
        return self.data_dir / "appointments.db"

    @property
    def transcripts_dir(self) -> Path:
        return self.data_dir / "transcripts"


def _get(env: Mapping[str, str], name: str) -> str | None:
    value = env.get(name, "").strip()
    return value or None


def _missing(name: str) -> ConfigError:
    return ConfigError(
        f"{name} is not set. Get a free key at {SIGNUP_URLS[name]} and add it to .env."
    )


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Build settings from `env` (defaults to os.environ). Raises ConfigError."""
    env = os.environ if env is None else env

    # Groq is always required: it does speech-to-text even when Gemini is the LLM.
    groq_key = _get(env, "GROQ_API_KEY")
    if not groq_key:
        raise _missing("GROQ_API_KEY")

    provider = (_get(env, "LLM_PROVIDER") or "groq").lower()
    if provider not in LLM_PROVIDERS:
        raise ConfigError(
            f"LLM_PROVIDER={provider!r} is not supported. Use one of: {', '.join(LLM_PROVIDERS)}."
        )

    google_key = _get(env, "GOOGLE_API_KEY")
    if provider == "gemini" and not google_key:
        raise _missing("GOOGLE_API_KEY")

    speed_raw = _get(env, "KOKORO_SPEED") or "1.0"
    try:
        speed = float(speed_raw)
    except ValueError as e:
        raise ConfigError(f"KOKORO_SPEED must be a number, got {speed_raw!r}.") from e
    if not 0.5 <= speed <= 2.0:
        raise ConfigError("KOKORO_SPEED must be between 0.5 and 2.0.")

    device = (_get(env, "KOKORO_DEVICE") or "auto").lower()
    if device not in KOKORO_DEVICES:
        raise ConfigError(
            f"KOKORO_DEVICE={device!r} is not supported. Use one of: {', '.join(KOKORO_DEVICES)}."
        )

    language = (_get(env, "AGENT_LANGUAGE") or "en").lower()
    if language not in AGENT_LANGUAGES:
        raise ConfigError(
            f"AGENT_LANGUAGE={language!r} is not supported. "
            f"Use one of: {', '.join(AGENT_LANGUAGES)}."
        )

    effort = (_get(env, "GROQ_REASONING_EFFORT") or "low").lower()
    if effort not in REASONING_EFFORTS:
        raise ConfigError(
            f"GROQ_REASONING_EFFORT={effort!r} is not supported. "
            f"Use one of: {', '.join(REASONING_EFFORTS)}."
        )

    return Settings(
        groq_api_key=groq_key,
        llm_provider=provider,
        google_api_key=google_key,
        groq_llm_model=_get(env, "GROQ_LLM_MODEL"),
        groq_stt_model=_get(env, "GROQ_STT_MODEL"),
        # "off" sends no value, for Groq models that reject the parameter.
        groq_reasoning_effort=None if effort == "off" else effort,
        gemini_model=_get(env, "GEMINI_MODEL"),
        agent_language=language,
        kokoro_voice=_get(env, "KOKORO_VOICE") or DEFAULT_VOICES[language],
        kokoro_speed=speed,
        kokoro_device=device,
        sarvam_api_key=_get(env, "SARVAM_API_KEY"),
        sarvam_voice=(_get(env, "SARVAM_VOICE") or "priya").lower(),
        clinic_name=_get(env, "CLINIC_NAME") or "Sunrise Clinic",
        data_dir=Path(_get(env, "DATA_DIR") or "."),
    )
