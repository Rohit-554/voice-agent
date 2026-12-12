from types import SimpleNamespace

import pytest

from voice_agent.speech import drop_foreign_script, strip_unspeakable, text_transforms


@pytest.mark.parametrize(
    "raw, spoken",
    [
        ("(Waiting for the caller's phone number)", ""),
        ("Sure. (pauses) Which day?", "Sure. Which day?"),
        ("Booked [internal note] for Monday.", "Booked for Monday."),
        (r"\(\sin\theta + \cos\theta\) can be rewritten", "+ can be rewritten"),
        (r"\[ \sqrt{2}\,\sin\left(\theta + \tfrac{\pi}{4}\right) \]", ""),
        ("Your appointment is at nine thirty AM.", "Your appointment is at nine thirty AM."),
    ],
)
async def test_strip_unspeakable(raw, spoken):
    assert await strip_unspeakable(raw) == spoken


async def test_full_chain_strips_markdown_and_spaces_phone_digits():
    text = "**Booked**. We'll call 7870852837 (if needed)."
    for _, transform in text_transforms():
        text = await transform(text, "sentence")
    assert text == "Booked. We'll call 7 8 7 0 8 5 2 8 3 7."


def test_kokoro_uses_the_speech_transforms(monkeypatch):
    from voice_agent import services
    from voice_agent.config import load_settings

    captured = {}

    class FakeKokoro:
        Settings = services.KokoroTTSService.Settings

        def __init__(self, **kwargs):
            captured.update(kwargs)
            self._kokoro = SimpleNamespace(tokenizer=SimpleNamespace(phonemize=lambda t, *a: t))

    monkeypatch.setattr(services, "KokoroTTSService", FakeKokoro)
    monkeypatch.setattr(services, "select_kokoro_provider", lambda _d: "CPUExecutionProvider")
    services.build_tts(load_settings({"GROQ_API_KEY": "k"}))
    assert ("*", strip_unspeakable) in captured["text_transforms"]


@pytest.mark.parametrize(
    "garbled",
    ["I\u2019m only \u2026 \u2026...", "The \u2026 \u2026......\u2026 The", "a \ufffd b \ufffd"],
)
async def test_drops_degenerate_output(garbled):
    assert await strip_unspeakable(garbled) == ""


async def test_keeps_a_single_ellipsis():
    assert await strip_unspeakable("Let me see... yes, four PM.") == "Let me see... yes, four PM."


async def test_drops_words_in_other_scripts():
    assert await drop_foreign_script("консультация fee पाँच सौ रुपये है।") == "fee पाँच सौ रुपये है।"


async def test_keeps_devanagari_latin_and_digits():
    text = "सुबह साढ़े दस बजे, doctor से मिलिए, 112 पर कॉल करें।"
    assert await drop_foreign_script(text) == text


def test_only_hindi_drops_other_scripts():
    assert ("*", drop_foreign_script) in text_transforms("hi")
    assert ("*", drop_foreign_script) not in text_transforms("en")
