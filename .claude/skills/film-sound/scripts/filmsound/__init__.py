"""Film sound without a microphone: find free recordings, shape them, place them against a picture, and mix."""

from .clip import PLACES, ROOMS, SR, Clip, layers, load
from .film import Film
from .instruments import GROUPS, INSTRUMENTS, chord, melody, note
from .library import LIBRARIES, find

__all__ = [
    "GROUPS", "INSTRUMENTS", "LIBRARIES", "PLACES", "ROOMS", "SR",
    "Clip", "Film", "chord", "find", "layers", "load", "melody", "note",
]
