from pipecat.services.groq.stt import GroqSTTService
from pipecat.services.sarvam.stt import SarvamHttpSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.transcriptions.language import Language

from voice_agent import services
from voice_agent.config import load_settings

HINDI_WITH_KEY = {"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "hi", "SARVAM_API_KEY": "s"}


def test_sarvam_only_for_hindi_with_a_key():
    assert load_settings(HINDI_WITH_KEY).uses_sarvam
    assert not load_settings({**HINDI_WITH_KEY, "SARVAM_API_KEY": ""}).uses_sarvam
    assert not load_settings({**HINDI_WITH_KEY, "AGENT_LANGUAGE": "en"}).uses_sarvam


def test_hindi_speech_to_text_uses_sarvam_codemix():
    stt = services.build_stt(load_settings(HINDI_WITH_KEY))
    assert isinstance(stt, SarvamHttpSTTService)
    assert stt._settings.model == "saaras:v4"


def test_english_keeps_whisper_even_with_a_sarvam_key():
    stt = services.build_stt(load_settings({**HINDI_WITH_KEY, "AGENT_LANGUAGE": "en"}))
    assert isinstance(stt, GroqSTTService)


def test_hindi_voice_uses_sarvam_bulbul(monkeypatch):
    monkeypatch.setattr(services, "select_kokoro_provider", lambda _d: 1 / 0)  # Kokoro unused
    tts = services.build_tts(load_settings({**HINDI_WITH_KEY, "SARVAM_VOICE": "Ritu"}))
    assert isinstance(tts, SarvamTTSService)
    assert tts._settings.model == "bulbul:v3"
    assert tts._settings.voice == "ritu"
    assert tts._settings.language == Language.HI_IN
