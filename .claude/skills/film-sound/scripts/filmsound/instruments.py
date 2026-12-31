"""Recorded instruments played by note name: note("piano", "A4", 3), chord("strings", "D3 A3 F4", 8), melody("piano", "A4 D5 - E4")."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import cached_property, lru_cache

import numpy as np

from .clip import SR, Clip, follow_on, hertz, layers, load, midi, name_of
from .library import LIBRARIES

PITCH = r"([A-G]#?\d)"
FURTHEST = 5  # semitones a recording may be moved before it stops sounding like the instrument


@dataclass(frozen=True, eq=False)
class Instrument:
    """Where the notes are.

    Octaves, cents and gaps were measured. Several libraries name their files an octave low, and some notes
    were recorded where the room swallowed the pitch itself and left only its overtones.
    """

    library: str
    soft: str
    loud: str = ""
    octaves: int = 0
    cents: dict[str, int] = field(default_factory=dict)
    hollow: tuple[str, ...] = ()  # file names of notes without a bottom
    lowest: str = "A0"
    holds: bool = True  # False for struck and plucked sounds, which can only die away

    @cached_property
    def _recordings(self) -> dict[bool, list[tuple[float, str]]]:
        found = {}
        for loud, pattern in ((False, self.soft), (True, self.loud or self.soft)):
            matches = ((re.search(pattern, path), path) for path in LIBRARIES[self.library].paths)
            notes = [(midi(m[1]) + 12 * self.octaves + self.cents.get(m[1], 0) / 100, path)
                     for m, path in matches if m and m[1] not in self.hollow]
            found[loud] = sorted(n for n in notes if n[0] >= midi(self.lowest) - 0.5)
        return found

    def nearest(self, pitch: str, loud: bool) -> tuple[str, float]:
        """The closest recording and how many semitones it must move."""
        recordings = self._recordings[loud]
        number, path = min(recordings, key=lambda r: abs(r[0] - midi(pitch)))
        if abs(number - midi(pitch)) > FURTHEST:
            lowest, highest = (name_of(number) for number in (recordings[0][0], recordings[-1][0]))
            raise ValueError(f"{pitch} is outside this instrument, which plays from {lowest} to {highest}")
        return path, midi(pitch) - number


def _section(folder: str, soft: str = "_v1", loud: str = "_v2") -> Instrument:
    return Instrument("orchestra", rf"{folder}/.*_{PITCH}{soft}", rf"{folder}/.*_{PITCH}{loud}", octaves=1)


INSTRUMENTS = {
    "organ": Instrument("instruments", rf"Pipe Organ/Quiet/.*Quiet_{PITCH}", octaves=1, hollow=("D#1",)),
    "organ_full": Instrument("instruments", rf"Pipe Organ/Loud/.*Open_{PITCH}", lowest="C4"),
    "organ_pedal": Instrument("instruments", rf"Pipe Organ/Loud Pedal/.*Pedal_{PITCH}"),
    "piano": Instrument("instruments", rf"Steinway B/Sus/.*Close_{PITCH}_vl2", rf"Steinway B/Sus/.*Close_{PITCH}_vl4", holds=False),
    "harp": Instrument("instruments", rf"Concert Harp/KSHarp_{PITCH}_mf", rf"Concert Harp/KSHarp_{PITCH}_f\d", holds=False),
    "dan_tranh": Instrument("instruments", rf"Dan Tranh/Normal/{PITCH}_mf", rf"Dan Tranh/Normal/{PITCH}_ff", octaves=1, holds=False),
    "dan_tranh_tremolo": Instrument("instruments", rf"Dan Tranh/Tremolo/{PITCH}_", octaves=1),
    "glass": Instrument("instruments", rf"Wine Glasses/Sustains/Slow/.*_{PITCH}_", octaves=1,
                        cents={"D#4": 31, "F#4": -10, "A#4": 55, "D5": 5}),
    "bowed_vibes": Instrument("instruments", rf"Vibraphone/Bowed/.*bowed_{PITCH}", octaves=1),
    "violins": _section("Violin Section/susVib"),
    "violas": _section("Viola Section/susvib"),
    "cellos": _section("Cello Section/susvib", loud="_v3"),
    "basses": _section("Solo Contrabass/SusVib", loud="_v3"),
    "violins_tremolo": _section("Violin Section/Trem"),
    "violas_tremolo": _section("Viola Section/trem"),
    "cellos_tremolo": _section("Cello Section/trem", soft="_v[12]"),
    "horn": _section("F Horn/sus", loud="_v3"),
    "trombone": _section("Tenor Trombone/sus", loud="_v3"),
    "tuba": _section("Tuba/sus", loud="_v3"),
}

# Groups that hand each note to the player whose range suits it: (highest note, instrument).
GROUPS = {
    "strings": (("F#2", "basses"), ("F#3", "cellos"), ("C#4", "violas"), ("B8", "violins")),
    "strings_tremolo": (("F#3", "cellos_tremolo"), ("C#4", "violas_tremolo"), ("B8", "violins_tremolo")),
    "brass": (("F#2", "tuba"), ("C#3", "trombone"), ("B8", "horn")),
}


def _player(name: str, pitch: str) -> Instrument:
    if name in GROUPS:
        name = next(player for highest, player in GROUPS[name] if midi(pitch) <= midi(highest))
    if name not in INSTRUMENTS:
        raise ValueError(f"no instrument '{name}'; there are {', '.join([*INSTRUMENTS, *GROUPS])}")
    return INSTRUMENTS[name]


def _without_lead_in(samples: np.ndarray) -> np.ndarray:
    level = np.abs(samples).max(1)
    first = int(np.argmax(level > level.max() * 10 ** (-42 / 20)))
    return samples[max(0, first - int(0.012 * SR)) :]


def _held(samples: np.ndarray, length: int) -> np.ndarray:
    """Make a sustained note last by repeating its steady middle."""
    block = SR // 4
    level = np.sqrt((samples[: len(samples) // block * block].reshape(-1, block, 2) ** 2).mean((1, 2)))
    steady = np.where(level > 0.7 * np.median(level[level > 0.25 * level.max()]))[0]
    b = max(int(steady[-1]), 2) * block
    a = int(0.4 * b)
    out = samples[:b]
    while len(out) < length:
        out = follow_on(out, samples, a, b - a, min(int(0.5 * SR), (b - a) // 3))
    return out


@lru_cache(maxsize=64)
def _recording(library: str, path: str, semitones: float, lowest_hz: float) -> Clip:
    clip = load(f"{library}/{path}").pitch(semitones).highpass(lowest_hz)  # below the note there is only room noise
    samples = _without_lead_in(clip.samples)
    loudest = max(np.sqrt((samples[k : k + SR] ** 2).mean()) for k in range(0, max(1, len(samples) - SR // 2), SR // 2))
    return Clip(samples * 10 ** (-24 / 20) / loudest, clip.sources)  # every note at the same strength


def note(instrument: str, pitch: str, seconds: float, attack: float = 0.02, release: float = 0.8, loud: bool = False) -> Clip:
    """One note. `seconds` is how long it is held before `release` begins."""
    player = _player(instrument, pitch)
    path, semitones = player.nearest(pitch, loud)
    clip = _recording(player.library, path, round(semitones, 2), 0.6 * hertz(midi(pitch)))
    length = int((seconds + release) * SR)
    samples = clip.samples
    if player.holds and len(samples) < length:
        samples = _held(samples, length)
    samples = samples[:length]
    t = np.arange(len(samples)) / SR
    end = len(samples) / SR
    shape = np.clip(t / max(attack, 1e-3), 0, 1) ** 1.5 * np.clip((end - t) / min(release, end), 0, 1) ** 1.5
    return Clip((samples * shape[:, None]).astype(np.float32), clip.sources)


def chord(instrument: str, pitches: str, seconds: float, attack: float = 1.5, release: float = 1.5, loud: bool = False) -> Clip:
    """Notes together, low ones left and high ones right, as an orchestra sits."""
    names = pitches.split()
    places = np.linspace(-0.3, 0.3, len(names)) if len(names) > 1 else [0.0]
    return layers(*(note(instrument, n, seconds, attack, release, loud).pan(p) for n, p in zip(names, places)))


def melody(instrument: str, pitches: str, step: float = 1.0, hold: float = 2.5, last: float = 5.0, loud: bool = False) -> Clip:
    """Notes one after another, `step` seconds apart; '-' is a rest. Each rings over the next."""
    names = pitches.split()
    played = [
        note(instrument, name, last if k == len(names) - 1 else hold, 0.004, 1.5, loud)
        .gain((0, -1.5, -1.0, -2.5)[k % 4])
        .pan((-0.12, 0.10, 0.02, -0.05)[k % 4])
        .after(k * step)
        for k, name in enumerate(names)
        if name != "-"
    ]
    return layers(*played)
