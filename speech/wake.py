"""The wake phrase, as a small speech model tends to hear it."""

import os
import re

_HEARD = re.compile(r"\b(hey|hay|hi|ok|okay)[,.!]?\s+(desk|holo\w*|hollow|halo|hola)\b", re.I)


def is_wake(text: str) -> bool:
    own = " ".join(re.findall(r"\w+", os.getenv("HOLODESK_WAKE_WORD_PHRASE", "hey holo").lower()))
    return bool(_HEARD.search(text or "")) or bool(own) and own in " ".join(re.findall(r"\w+", (text or "").lower()))
