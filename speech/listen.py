"""
Knowing when a spoken sentence is over, by reading it while it is being said.

record_with_vad() used to wait five seconds of silence after every command. Now
each short pause is transcribed at once, in the background: a command HoloDesk
knows ends right there, a finished sentence after about a second, and only words
that clearly go on ("open the ...") get the long wait.
"""

from __future__ import annotations

import re
import threading
import time

PAUSE_MS, KNOWN_MS, SHORT_MS, LONG_MS = 400, 400, 1200, 2200
WHILE_TALKING_SEC = 3.5                 # Groq's free tier takes 20 requests a minute
_GOES_ON = re.compile(r"\b(and|then|to|the|a|an|my|your|with|for|of|in|on|at|that|this|so|but|or|because|if|when|from|is|are|um|uh|please|send|say|write|type|"
                      r"open|called|named|search|tell|अनि|र|भने)[,.…]*$", re.I)


class Listener:
    """tick() on every recorded chunk; True means the sentence is over, and `text` holds it."""

    def __init__(self, transcribe, known=lambda text: False, hear=lambda text: None, max_ms: int = 5000, chunk_ms: int = 100):
        self._transcribe, self._known, self._hear, self._max, self._chunk = transcribe, known, hear, max_ms, chunk_ms
        self.text, self._upto, self._last, self._worker, self._wait = "", 0, 0.0, None, max_ms

    def tick(self, frames: list, silent: int) -> bool:
        """`silent`: how many of the last chunks were quiet."""
        spoken, quiet, now = len(frames) - silent, silent * self._chunk, time.monotonic()
        if self.text and self._upto >= spoken:
            return quiet >= self._wait
        idle = self._worker is None or not self._worker.is_alive()
        if idle and self._upto < spoken and (quiet >= PAUSE_MS and now - self._last > 1 or not quiet and spoken * self._chunk > 1500
                                             and now - self._last > WHILE_TALKING_SEC):
            self._last = now
            self._worker = threading.Thread(target=self._read, args=(list(frames), spoken), daemon=True, name="listen")
            self._worker.start()
        return False

    def _read(self, frames: list, spoken: int) -> None:
        text = self._transcribe(frames)
        if not text:
            return
        self._wait = (KNOWN_MS if self._known(text) else self._max if _GOES_ON.search(text) else SHORT_MS if len(text.split()) <= 12 else LONG_MS)
        self.text, self._upto = text, spoken
        self._hear(text)
