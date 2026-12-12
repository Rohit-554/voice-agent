import pytest

from voice_agent.config import ConfigError, load_settings

SECRET = "gsk_test_secret_value"


def test_defaults_to_groq():
    s = load_settings({"GROQ_API_KEY": SECRET})
    assert s.llm_provider == "groq"
    assert s.kokoro_voice == "af_heart"
    assert s.groq_llm_model is None


def test_gemini_selected():
    s = load_settings({"GROQ_API_KEY": SECRET, "LLM_PROVIDER": "Gemini", "GOOGLE_API_KEY": "g"})
    assert s.llm_provider == "gemini"


def test_missing_groq_key_names_variable_and_signup_url():
    with pytest.raises(ConfigError, match="GROQ_API_KEY.*console.groq.com"):
        load_settings({})


def test_gemini_without_google_key():
    with pytest.raises(ConfigError, match="GOOGLE_API_KEY.*aistudio.google.com"):
        load_settings({"GROQ_API_KEY": SECRET, "LLM_PROVIDER": "gemini"})


def test_unknown_provider_lists_supported_values():
    with pytest.raises(ConfigError, match="groq, gemini"):
        load_settings({"GROQ_API_KEY": SECRET, "LLM_PROVIDER": "openai"})


def test_errors_never_include_key_values():
    with pytest.raises(ConfigError) as exc:
        load_settings({"GROQ_API_KEY": SECRET, "LLM_PROVIDER": "nope"})
    assert SECRET not in str(exc.value)


def test_blank_values_count_as_unset():
    with pytest.raises(ConfigError, match="GROQ_API_KEY"):
        load_settings({"GROQ_API_KEY": "   "})


def test_bad_speed():
    with pytest.raises(ConfigError, match="KOKORO_SPEED"):
        load_settings({"GROQ_API_KEY": SECRET, "KOKORO_SPEED": "fast"})


def test_kokoro_device_defaults_to_auto_and_rejects_unknown():
    assert load_settings({"GROQ_API_KEY": SECRET}).kokoro_device == "auto"
    with pytest.raises(ConfigError, match="auto, cpu, cuda"):
        load_settings({"GROQ_API_KEY": SECRET, "KOKORO_DEVICE": "tpu"})


def test_unsupported_agent_language_is_rejected():
    with pytest.raises(ConfigError, match="AGENT_LANGUAGE"):
        load_settings({"GROQ_API_KEY": "k", "AGENT_LANGUAGE": "fr"})
