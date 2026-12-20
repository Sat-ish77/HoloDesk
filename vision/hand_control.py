"""
Optional hand mouse: press M in the HoloDesk window to turn it on and off.

    point (index finger up)          moves the real mouse
    pinch while pointing             clicks once
    three fingers up, move sideways  previous / next tab
    three fingers up, move up/down   volume

Pure arithmetic on hand landmarks, so it is tested without a camera. Cameras
and hands differ: the numbers below are the knobs to turn.
"""

from __future__ import annotations

REACH = 0.15            # this much of the picture's edge is cut off, so the corners are reachable
SMOOTH = 0.35           # 1 follows every tremble, 0.1 lags
PINCH, RELEASE = 0.05, 0.08
SWIPE, RAISE = 0.18, 0.07
REST = 0.8              # seconds before another swipe


class HandControl:
    def __init__(self):
        self.reset()

    def reset(self) -> None:
        self._at = self._anchor = None
        self._pinched, self._swiped = False, -REST

    def update(self, hand, now: float) -> list[tuple]:
        """Landmarks of one frame (None: no hand) -> what to do."""
        if hand is None:
            self._at = self._anchor = None
            self._pinched = False
            return []
        lm = hand.landmark
        index, middle, ring, pinky = (lm[tip].y < lm[base].y for tip, base in ((8, 5), (12, 9), (16, 13), (20, 17)))
        if index and middle and ring and not pinky:
            self._at = None
            return self._three(lm[12].x, lm[12].y, now)
        self._anchor = None
        if not index or middle or ring or pinky:
            self._at = None
            self._pinched = False
            return []
        gap = ((lm[4].x - lm[8].x) ** 2 + (lm[4].y - lm[8].y) ** 2) ** 0.5
        if self._pinched:
            self._pinched = gap < RELEASE
            return []
        if gap < PINCH:                         # the pointer stays where it was: pinching moves the fingertip
            self._pinched = True
            return [("click",)]
        if gap < RELEASE:
            return []
        x, y = (min(1.0, max(0.0, (v - REACH) / (1 - 2 * REACH))) for v in (lm[8].x, lm[8].y))
        if self._at:
            x, y = (old + (new - old) * SMOOTH for old, new in zip(self._at, (x, y)))
        self._at = (x, y)
        return [("move", x, y)]

    def _three(self, x: float, y: float, now: float) -> list[tuple]:
        if self._anchor is None:
            self._anchor = (x, y)
            return []
        dx, dy = x - self._anchor[0], y - self._anchor[1]
        if abs(dx) >= SWIPE and abs(dx) > abs(dy):
            self._anchor = (x, y)
            if now - self._swiped < REST:
                return []
            self._swiped = now
            return [("tab", "next" if dx > 0 else "previous")]
        if abs(dy) >= RAISE and abs(dy) > abs(dx):
            self._anchor = (self._anchor[0], y)
            return [("volume", "up" if dy < 0 else "down")]
        return []
