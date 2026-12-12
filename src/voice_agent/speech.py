"""Text clean-up applied to every sentence before it is spoken."""

import re

from loguru import logger
from pipecat.utils.text.transforms.voice_formatter import VoiceFormatter

_LATEX_DELIMITERS = re.compile(r"\\[()\[\],;:! ]|\$\$?")
_LATEX_COMMAND = re.compile(r"\\[a-zA-Z]+")
_BRACKETED = re.compile(r"\([^()]*\)|\[[^\[\]]*\]|\{[^{}]*\}")
_LEFTOVER = re.compile(r"[\\{}\[\]()_^]")
_SPACES = re.compile(r"\s{2,}")
# Ellipses or replacement characters, a sign the model's output has degenerated.
_GARBLE = re.compile(r"\u2026|\.{3}|\ufffd")


async def strip_unspeakable(text: str, _text_type: str = "*") -> str:
    """Drop LaTeX, bracketed or parenthetical asides, and the symbols they leave behind."""
    if len(_GARBLE.findall(text)) >= 2:
        return ""
    text = _LATEX_DELIMITERS.sub(" ", text)
    text = _LATEX_COMMAND.sub(" ", text)
    # Repeat so nested asides like "(see (a))" go too.
    for _ in range(3):
        text, count = _BRACKETED.subn(" ", text)
        if not count:
            break
    text = _LEFTOVER.sub(" ", text)
    text = _SPACES.sub(" ", text).strip()
    text = re.sub(r"\s+([.,!?;:])", r"\1", text)
    return text if re.search(r"\w", text) else ""


# A word with a letter that is neither Devanagari nor basic Latin, e.g. Cyrillic.
_FOREIGN_WORD = re.compile(r"\S*[^\W\d_\u0900-\u097FA-Za-z]\S*")


async def drop_foreign_script(text: str, _text_type: str = "*") -> str:
    """Drop words the Hindi voice cannot pronounce. Gemini occasionally writes one in Cyrillic."""
    dropped = _FOREIGN_WORD.findall(text)
    if not dropped:
        return text
    logger.warning(f"Not speaking words in an unsupported script: {dropped}")
    text = _SPACES.sub(" ", _FOREIGN_WORD.sub(" ", text)).strip()
    return text if re.search(r"\w", text) else ""


def text_transforms(language: str = "en") -> list:
    if language == "en":
        return [("*", strip_unspeakable), ("*", VoiceFormatter())]
    # The other expansions write English words ("five hundred rupees"), which a Hindi
    # voice mispronounces.
    formatter = VoiceFormatter(
        expand_phone_numbers=False,
        normalize_acronyms=False,
        expand_currency=False,
        expand_percentages=False,
        expand_units=False,
        email_to_speech=False,
        normalize_dates=False,
    )
    return [("*", strip_unspeakable), ("*", drop_foreign_script), ("*", formatter)]
