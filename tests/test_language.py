from datetime import datetime

import pytest
from pipecat.transcriptions.language import Language

from voice_agent import services
from voice_agent.bot import system_prompt
from voice_agent.config import load_settings
from voice_agent.language import profile, spoken_time_hi
from voice_agent.services import build_stt, strip_language_marks
from voice_agent.tools.appointments import spoken_time


def at(hour, minute=0):
    return datetime(2026, 12, 12, hour, minute)


@pytest.mark.parametrize(
    "slot, spoken",
    [
        (at(9), "सुबह नौ बजे"),
        (at(10, 30), "सुबह साढ़े दस बजे"),
        (at(12, 30), "दोपहर साढ़े बारह बजे"),
        (at(13, 30), "दोपहर डेढ़ बजे"),
        (at(14, 30), "दोपहर ढाई बजे"),
        (at(16), "शाम चार बजे"),
    ],
)
def test_hindi_spoken_times(slot, spoken):
    assert spoken_time_hi(slot) == spoken


def test_profiles():
    hi = profile("hi", "Sunrise Clinic")
    assert (hi.stt_language, hi.tts_language) == (Language.HI, Language.HI)
    assert hi.spoken_time is spoken_time_hi and hi.holding_line == "एक मिनट।"
    en = profile("en", "Sunrise Clinic")
    assert en.spoken_time is spoken_time and en.prompt_addendum is None


def test_hindi_settings_and_default_voice():
    s = load_settings({"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "hi"})
    assert (s.agent_language, s.kokoro_voice) == ("hi", "hf_alpha")
    s = load_settings({"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "hi", "KOKORO_VOICE": "hm_omega"})
    assert s.kokoro_voice == "hm_omega"
    assert load_settings({"GROQ_API_KEY": "k"}).kokoro_voice == "af_heart"


def test_whisper_listens_for_hinglish():
    stt = build_stt(load_settings({"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "hi"}))
    assert stt._settings.language == Language.HI
    assert "Hinglish" in stt._settings.prompt


def test_hindi_prompt_adds_language_rules():
    hi = load_settings({"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "hi"})
    en = load_settings({"GROQ_API_KEY": "k"})
    assert "## Language" in system_prompt(hi) and "Devanagari" in system_prompt(hi)
    assert "## Language" not in system_prompt(en)


def test_kokoro_speaks_hindi(monkeypatch):
    captured = {}

    class FakeKokoro:
        Settings = services.KokoroTTSService.Settings

        def __init__(self, **kwargs):
            captured.update(kwargs)
            self._kokoro = type("K", (), {"tokenizer": type("T", (), {})()})()
            self._kokoro.tokenizer.phonemize = lambda t, *a: t

    monkeypatch.setattr(services, "KokoroTTSService", FakeKokoro)
    monkeypatch.setattr(services, "select_kokoro_provider", lambda _d: "CPUExecutionProvider")
    services.build_tts(load_settings({"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "hi"}))
    assert captured["settings"].language == Language.HI
    assert captured["settings"].voice == "hf_alpha"


def test_language_marks_are_removed_from_phonemes():
    class Tokenizer:
        def phonemize(self, text, lang="en-us", norm=True):
            return "hˌəm (en)dʒˈɛnəɹəl(hi) dˈeːteː"

    kokoro = type("K", (), {})()
    kokoro.tokenizer = Tokenizer()
    strip_language_marks(kokoro)
    assert kokoro.tokenizer.phonemize("x", "hi") == "hˌəm dʒˈɛnəɹəl dˈeːteː"
