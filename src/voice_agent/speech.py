"""Text clean-up applied to every sentence before it is spoken."""

import re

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


def text_transforms() -> list:
    return [("*", strip_unspeakable), ("*", VoiceFormatter())]
