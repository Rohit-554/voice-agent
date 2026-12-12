"""Builds the STT, LLM and TTS services from settings."""

import os
import re

from loguru import logger
from pipecat.services.google.llm import GoogleLLMService
from pipecat.services.groq.llm import GroqLLMService
from pipecat.services.groq.stt import GroqSTTService
from pipecat.services.kokoro.tts import KokoroTTSService
from pipecat.services.llm_service import LLMService
from pipecat.services.sarvam.stt import SarvamHttpSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.services.stt_service import STTService
from pipecat.services.tts_service import TTSService
from pipecat.transcriptions.language import Language

from voice_agent.config import Settings
from voice_agent.language import profile
from voice_agent.speech import text_transforms


def _model(value: str | None) -> dict:
    # Only pass a model when one is set, so Pipecat's current default applies otherwise.
    return {"model": value} if value else {}


def build_stt(settings: Settings) -> STTService:
    if settings.uses_sarvam:
        logger.info("Speech-to-text: Sarvam saaras:v4 (codemix)")
        # codemix writes Hindi in Devanagari and English words in Latin script.
        return SarvamHttpSTTService(
            api_key=settings.sarvam_api_key,
            mode="codemix",
            keyterms=[settings.clinic_name, "appointment", "doctor", "consultation fee"],
            settings=SarvamHttpSTTService.Settings(language=Language.HI_IN),
        )
    lang = profile(settings.agent_language, settings.clinic_name)
    return GroqSTTService(
        api_key=settings.groq_api_key,
        settings=GroqSTTService.Settings(
            language=lang.stt_language, prompt=lang.stt_prompt, **_model(settings.groq_stt_model)
        ),
    )


DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


class FailFastGroqLLMService(GroqLLMService):
    """Groq without the SDK's own retries, which wait out Retry-After before a failover."""

    def create_client(self, *args, **kwargs):
        return super().create_client(*args, **kwargs).with_options(max_retries=0)


def build_llm(
    settings: Settings,
    system_instruction: str,
    provider: str | None = None,
    fail_fast: bool = False,
) -> LLMService:
    if (provider or settings.llm_provider) == "gemini":
        return GoogleLLMService(
            api_key=settings.google_api_key,
            settings=GoogleLLMService.Settings(
                system_instruction=system_instruction,
                model=settings.gemini_model or DEFAULT_GEMINI_MODEL,
            ),
        )
    effort = (
        {"reasoning_effort": settings.groq_reasoning_effort}
        if settings.groq_reasoning_effort
        else {}
    )
    groq_class = FailFastGroqLLMService if fail_fast else GroqLLMService
    return groq_class(
        api_key=settings.groq_api_key,
        settings=GroqLLMService.Settings(
            system_instruction=system_instruction, **_model(settings.groq_llm_model), **effort
        ),
    )


def build_llms(settings: Settings, system_instruction: str) -> list[LLMService]:
    """The chosen LLM first, then the other provider as a backup when its key is set."""
    primary = settings.llm_provider
    backup = "gemini" if primary == "groq" else "groq"
    has_backup = backup == "groq" or bool(settings.google_api_key)
    llms = [build_llm(settings, system_instruction, primary, fail_fast=has_backup)]
    if has_backup:
        llms.append(build_llm(settings, system_instruction, backup))
    return llms


def select_kokoro_provider(device: str, available: list[str] | None = None) -> str:
    """Pick the ONNX Runtime provider for Kokoro and point kokoro-onnx at it via ONNX_PROVIDER."""
    import onnxruntime as ort

    available = ort.get_available_providers() if available is None else available
    use_cuda = device != "cpu" and "CUDAExecutionProvider" in available
    if device == "cuda" and not use_cuda:
        logger.warning(
            "KOKORO_DEVICE=cuda but the GPU build of ONNX Runtime is not installed. "
            "See 'GPU acceleration' in the README. Using the CPU."
        )
    if use_cuda and hasattr(ort, "preload_dlls"):
        # Loads the CUDA and cuDNN DLLs shipped in the nvidia-* pip packages.
        ort.preload_dlls()
    provider = "CUDAExecutionProvider" if use_cuda else "CPUExecutionProvider"
    os.environ["ONNX_PROVIDER"] = provider
    return provider


# espeak marks a switch to another language, e.g. an English word in Hindi, with "(en)" and
# "(hi)" in the phonemes, and Kokoro speaks the marks aloud. Text reaching the voice has had
# all brackets removed, so these can only be such marks.
_LANGUAGE_MARK = re.compile(r"\([a-z]{2,3}(?:-[a-z]+)?\)")


def strip_language_marks(kokoro) -> None:
    phonemize = kokoro.tokenizer.phonemize

    def without_marks(text, lang="en-us", norm=True):
        return _LANGUAGE_MARK.sub("", phonemize(text, lang, norm))

    kokoro.tokenizer.phonemize = without_marks


def build_tts(settings: Settings) -> TTSService:
    if settings.uses_sarvam:
        logger.info(f"Text-to-speech: Sarvam bulbul:v3, voice {settings.sarvam_voice}")
        return SarvamTTSService(
            api_key=settings.sarvam_api_key,
            settings=SarvamTTSService.Settings(
                model="bulbul:v3",
                voice=settings.sarvam_voice,
                language=Language.HI_IN,
                pace=settings.kokoro_speed,
            ),
            text_transforms=text_transforms(settings.agent_language),
        )
    provider = select_kokoro_provider(settings.kokoro_device)
    logger.info(f"Loading Kokoro TTS on {'GPU' if provider.startswith('CUDA') else 'CPU'}.")
    logger.info("The first run downloads the model (~300 MB), please wait.")
    tts = KokoroTTSService(
        settings=KokoroTTSService.Settings(
            voice=settings.kokoro_voice,
            speed=settings.kokoro_speed,
            language=profile(settings.agent_language, settings.clinic_name).tts_language,
        ),
        text_transforms=text_transforms(settings.agent_language),
    )
    strip_language_marks(tts._kokoro)
    return tts
