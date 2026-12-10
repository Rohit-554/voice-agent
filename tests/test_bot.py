from datetime import datetime

import pytest
from pipecat.services.google.llm import GoogleLLMService
from pipecat.services.groq.llm import GroqLLMService

from voice_agent.bot import system_prompt
from voice_agent.config import load_settings
from voice_agent.services import FailFastGroqLLMService, build_llm, build_llms, build_stt


@pytest.fixture
def settings():
    return load_settings({"GROQ_API_KEY": "k", "CLINIC_NAME": "Test Clinic"})


def test_prompt_has_clinic_date_time_and_info(settings):
    prompt = system_prompt(settings, now=datetime(2030, 1, 7, 14, 5))
    assert "Test Clinic" in prompt
    assert "Monday, 07 January 2030 (2030-01-07), 2:05 PM" in prompt
    assert "Services:" in prompt and "{" not in prompt


def test_groq_llm_by_default(settings):
    assert isinstance(build_llm(settings, "hi"), GroqLLMService)
    build_stt(settings)


def test_gemini_llm_when_selected():
    s = load_settings({"GROQ_API_KEY": "k", "LLM_PROVIDER": "gemini", "GOOGLE_API_KEY": "g"})
    assert isinstance(build_llm(s, "hi"), GoogleLLMService)


def test_user_aggregator_has_vad():
    # Without VAD, Groq Whisper never receives a speech segment and the agent hears nothing.
    from pipecat.audio.vad.silero import SileroVADAnalyzer
    from pipecat.processors.aggregators.llm_context import LLMContext

    from voice_agent.bot import build_aggregators

    user, _ = build_aggregators(LLMContext())
    assert isinstance(user._params.vad_analyzer, SileroVADAnalyzer)


def test_reasoning_effort_and_whisper_prompt(settings):
    llm = build_llm(settings, "hi")
    assert llm._settings.reasoning_effort == "low"
    stt = build_stt(settings)
    assert "Test Clinic appointment booking" in stt._settings.prompt


def test_reasoning_effort_off_sends_nothing():
    s = load_settings({"GROQ_API_KEY": "k", "GROQ_REASONING_EFFORT": "off"})
    assert s.groq_reasoning_effort is None
    assert build_llm(s, "hi")._settings.reasoning_effort is None


def test_gemini_backup_only_with_a_key(settings):
    assert [type(x) for x in build_llms(settings, "hi")] == [GroqLLMService]
    both = load_settings({"GROQ_API_KEY": "k", "GOOGLE_API_KEY": "g"})
    llms = build_llms(both, "hi")
    assert [type(x) for x in llms] == [FailFastGroqLLMService, GoogleLLMService]
    assert llms[0]._client.max_retries == 0
    assert llms[1]._settings.model == "gemini-3.5-flash-lite"


def test_gemini_primary_keeps_groq_as_backup():
    s = load_settings({"GROQ_API_KEY": "k", "LLM_PROVIDER": "gemini", "GOOGLE_API_KEY": "g"})
    assert [type(x) for x in build_llms(s, "hi")] == [GoogleLLMService, GroqLLMService]
