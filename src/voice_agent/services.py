"""Builds the STT, LLM and TTS services from settings."""

from loguru import logger
from pipecat.services.google.llm import GoogleLLMService
from pipecat.services.groq.llm import GroqLLMService
from pipecat.services.groq.stt import GroqSTTService
from pipecat.services.kokoro.tts import KokoroTTSService
from pipecat.services.llm_service import LLMService

from voice_agent.config import Settings


def _model(value: str | None) -> dict:
    # Only pass a model when one is set, so Pipecat's current default applies otherwise.
    return {"model": value} if value else {}


def build_stt(settings: Settings) -> GroqSTTService:
    return GroqSTTService(
        api_key=settings.groq_api_key,
        settings=GroqSTTService.Settings(**_model(settings.groq_stt_model)),
    )


def build_llm(settings: Settings, system_instruction: str) -> LLMService:
    if settings.llm_provider == "gemini":
        return GoogleLLMService(
            api_key=settings.google_api_key,
            settings=GoogleLLMService.Settings(
                system_instruction=system_instruction, **_model(settings.gemini_model)
            ),
        )
    return GroqLLMService(
        api_key=settings.groq_api_key,
        settings=GroqLLMService.Settings(
            system_instruction=system_instruction, **_model(settings.groq_llm_model)
        ),
    )


def build_tts(settings: Settings) -> KokoroTTSService:
    logger.info("Loading Kokoro TTS. The first run downloads the model (~300 MB), please wait.")
    return KokoroTTSService(
        settings=KokoroTTSService.Settings(
            voice=settings.kokoro_voice, speed=settings.kokoro_speed
        ),
    )
