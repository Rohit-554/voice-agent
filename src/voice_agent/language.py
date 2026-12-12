"""Everything that changes with the agent's language, in one place."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from pipecat.transcriptions.language import Language

from voice_agent.tools.appointments import spoken_time

_HINDI_HOURS = {
    1: "एक", 2: "दो", 3: "तीन", 4: "चार", 5: "पाँच", 6: "छह",
    7: "सात", 8: "आठ", 9: "नौ", 10: "दस", 11: "ग्यारह", 12: "बारह",
}  # fmt: skip


def spoken_time_hi(slot: datetime) -> str:
    """Hindi clock time with the period of day, e.g. "सुबह साढ़े दस बजे"."""
    h = slot.hour
    period = "सुबह" if h < 12 else "दोपहर" if h < 16 else "शाम" if h < 19 else "रात"
    h12 = h % 12 or 12
    if slot.minute == 0:
        clock = f"{_HINDI_HOURS[h12]} बजे"
    elif slot.minute == 30:
        # 1:30 and 2:30 have their own words; other half hours take साढ़े.
        clock = {1: "डेढ़ बजे", 2: "ढाई बजे"}.get(h12, f"साढ़े {_HINDI_HOURS[h12]} बजे")
    else:
        clock = f"{_HINDI_HOURS[h12]} बजकर {slot.minute} मिनट"
    return f"{period} {clock}"


@dataclass(frozen=True)
class LanguageProfile:
    code: str
    stt_language: Language
    # Whisper's prompt biases spelling and vocabulary toward the call's domain.
    stt_prompt: str
    tts_language: Language
    holding_line: str
    spoken_time: Callable[[datetime], str]
    prompt_addendum: str | None


def profile(code: str, clinic_name: str) -> LanguageProfile:
    if code == "hi":
        return LanguageProfile(
            code="hi",
            stt_language=Language.HI,
            # A romanized Hinglish prompt keeps English words in Latin script.
            stt_prompt=(
                f"{clinic_name} appointment call in Hinglish. Namaste, appointment, doctor, "
                "kal, subah, shaam, phone number."
            ),
            tts_language=Language.HI,
            holding_line="एक मिनट।",
            spoken_time=spoken_time_hi,
            prompt_addendum="hinglish.md",
        )
    return LanguageProfile(
        code="en",
        stt_language=Language.EN,
        stt_prompt=f"{clinic_name} appointment booking call. Dates, times, names, phone numbers.",
        tts_language=Language.EN,
        holding_line="One moment.",
        spoken_time=spoken_time,
        prompt_addendum=None,
    )
