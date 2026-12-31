"""A piece of sound and what can be done to it. Every method returns a new Clip, so steps can be chained."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache, reduce

import numpy as np
import pyloudnorm
import soundfile
from scipy.signal import butter, fftconvolve, find_peaks, resample_poly, sosfilt, tf2sos

from .library import Source, locate

SR = 48_000
NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_METER = pyloudnorm.Meter(SR, block_size=0.4)


def db(value: float) -> float:
    return 20 * float(np.log10(max(value, 1e-12)))


def gain(decibels):
    return 10 ** (np.asarray(decibels) / 20)


def loudness(samples: np.ndarray) -> float:
    """Integrated loudness in LUFS. Sounds under 0.4 s are measured as if silence followed them."""
    short = int(0.4 * SR) + 1 - len(samples)
    return float(_METER.integrated_loudness(np.pad(samples, ((0, max(0, short)), (0, 0)))))


def midi(note: str) -> int:
    """'A4' -> 69."""
    return 12 * (int(note[-1]) + 1) + NAMES.index(note[:-1])


def name_of(number: float) -> str:
    """69.2 -> 'A4'."""
    near = round(number)
    return f"{NAMES[near % 12]}{near // 12 - 1}"


def hertz(number: float) -> float:
    return 440 * 2 ** ((number - 69) / 12)


def follow_on(out: np.ndarray, source: np.ndarray, start: int, size: int, overlap: int) -> np.ndarray:
    """Join a piece of `source` to the end of `out` so that neither a hum nor a hiss changes at the join.

    The piece may begin up to one slow wave later than `start`, where it falls in step with what came before.
    """
    tail = out[-overlap:]
    region = source[start : start + overlap + SR // 30].mean(1)
    start += int(np.argmax(fftconvolve(region, tail.mean(1)[::-1], "valid")))
    piece = source[start : start + size]
    head = piece[:overlap]
    fade = np.linspace(0, np.pi / 2, overlap)[:, None]
    leaving, coming = np.cos(fade), np.sin(fade)
    alike = np.clip((tail * head).sum() / np.sqrt((tail**2).sum() * (head**2).sum() + 1e-24), 0, 1)
    join = (tail * leaving + head * coming) / np.sqrt(1 + 2 * alike * leaving * coming)
    return np.concatenate([out[:-overlap], join, piece[overlap:]])


@dataclass(frozen=True)
class Clip:
    samples: np.ndarray  # (length, 2) at 48 kHz
    sources: frozenset[Source] = frozenset()

    @property
    def seconds(self) -> float:
        return len(self.samples) / SR

    @property
    def loudness(self) -> float:
        return loudness(self.samples)

    def _new(self, samples: np.ndarray) -> Clip:
        return Clip(samples.astype(np.float32), self.sources)

    def __add__(self, other: Clip) -> Clip:
        """Both at once, starting together."""
        samples = np.zeros((max(len(self.samples), len(other.samples)), 2))
        for clip in (self, other):
            samples[: len(clip.samples)] += clip.samples
        return Clip(samples.astype(np.float32), self.sources | other.sources)

    # --- length ---------------------------------------------------------------

    def cut(self, start: float, seconds: float | None = None) -> Clip:
        a = int(start * SR)
        return self._new(self.samples[a:] if seconds is None else self.samples[a : a + int(seconds * SR)])

    def after(self, seconds: float) -> Clip:
        """The same clip with silence in front of it."""
        return self._new(np.pad(self.samples, ((int(seconds * SR), 0), (0, 0))))

    def fade(self, rise: float = 0.0, fall: float = 0.0) -> Clip:
        t = np.arange(len(self.samples)) / SR
        envelope = np.ones(len(t))
        for seconds, distance in ((rise, t), (fall, self.seconds - t)):
            if seconds > 0:
                envelope *= np.sin(np.clip(distance / seconds, 0, 1) * np.pi / 2) ** 2
        return self._new(self.samples * envelope[:, None])

    def loop(self, seconds: float, cross: float = 2.0, seed: int = 1) -> Clip:
        """A bed longer than the recording: random pieces of it, joined so that no repeat can be heard."""
        length, total = len(self.samples), int(seconds * SR)
        if length >= total:
            return self.cut(0, seconds)
        overlap = int(min(cross, self.seconds / 4) * SR)
        rng = np.random.default_rng(seed)
        out = self.samples
        while len(out) < total:
            size = int(length * rng.uniform(0.6, 0.9))
            out = follow_on(out, self.samples, int(rng.integers(0, length - size)), size, overlap)
        return self._new(out[:total])

    # --- size and pitch -------------------------------------------------------

    def pitch(self, semitones: float) -> Clip:
        """Play it slower or faster, like tape: -12 is half speed, an octave lower, and sounds twice the size."""
        speed = Fraction(2 ** (semitones / 12)).limit_denominator(600)
        if speed == 1:
            return self
        return self._new(resample_poly(self.samples, speed.denominator, speed.numerator, axis=0))

    def stretch(self, factor: float, grain: float = 0.35, seed: int = 1) -> Clip:
        """Smear a sound over a longer time at the same pitch: a struck glass becomes weather."""
        size = int(grain * SR) & ~1
        window = (1 - np.linspace(-1, 1, size) ** 2) ** 1.25
        rng = np.random.default_rng(seed)
        source = np.pad(self.samples, ((size // 2, size), (0, 0)))
        count = int(self.seconds * factor * SR / (size // 2)) + 1
        out = np.zeros(((count + 1) * size // 2, 2))
        for k in range(count):
            a = int(k * (size // 2) / factor)
            piece = source[a : a + size]
            piece = np.pad(piece, ((0, size - len(piece)), (0, 0))) * window[:, None]
            spectrum = np.abs(np.fft.rfft(piece, axis=0))
            phases = np.exp(2j * np.pi * rng.random(spectrum.shape))
            out[k * size // 2 : k * size // 2 + size] += np.fft.irfft(spectrum * phases, size, axis=0) * window[:, None]
        return self._new(out)

    def hums(self, count: int = 4, low: float = 35, high: float = 700) -> list[tuple[float, str, int]]:
        """The steady tones in a recording, strongest first: (hertz, nearest note, cents away from it)."""
        size = 1 << 18
        mono = self.samples.mean(1)
        blocks = mono[: len(mono) // size * size].reshape(-1, size) if len(mono) >= size else np.pad(mono, (0, size - len(mono)))[None]
        power = (np.abs(np.fft.rfft(blocks * np.hanning(size), axis=1)) ** 2).mean(0)
        hz = np.arange(len(power)) * SR / size
        band = (hz > low) & (hz < high)
        level = 10 * np.log10(power[band] + 1e-16)
        floor = np.convolve(np.pad(level, 250, mode="edge"), np.ones(501) / 501, "valid")
        peaks, _ = find_peaks(level - floor, height=14, distance=20)
        strongest = peaks[np.argsort((level - floor)[peaks])[::-1][:count]]
        found = []
        for f in hz[band][strongest]:
            number = 69 + 12 * np.log2(f / 440)
            found.append((round(float(f), 1), name_of(number), round(100 * (number - round(number)))))
        return found

    def tune(self, note: str) -> Clip:
        """Shift the recording so its strongest hum lands on a note: 'D2', or 'D' for the nearest D."""
        hums = self.hums(1)
        if not hums:
            return self  # nothing steady enough to be out of tune
        here = 69 + 12 * np.log2(hums[0][0] / 440)
        if note[-1].isdigit():
            return self.pitch(midi(note) - here)
        return self.pitch((NAMES.index(note) - here + 6) % 12 - 6)

    # --- colour ---------------------------------------------------------------

    def _filter(self, kind: str, hz: float, order: int) -> Clip:
        return self._new(sosfilt(butter(order, hz, kind, fs=SR, output="sos"), self.samples, axis=0))

    def highpass(self, hz: float, order: int = 2) -> Clip:
        return self._filter("high", hz, order)

    def lowpass(self, hz: float, order: int = 2) -> Clip:
        return self._filter("low", hz, order)

    def bell(self, hz: float, decibels: float, octaves: float = 1.0) -> Clip:
        """Raise or lower one region."""
        w = 2 * np.pi * hz / SR
        a = 10 ** (decibels / 40)
        alpha = np.sin(w) * np.sinh(np.log(2) / 2 * octaves * w / np.sin(w))
        b = np.array([1 + alpha * a, -2 * np.cos(w), 1 - alpha * a])
        c = np.array([1 + alpha / a, -2 * np.cos(w), 1 - alpha / a])
        return self._new(sosfilt(tf2sos(b / c[0], c / c[0]), self.samples, axis=0))

    def drive(self, amount: float) -> Clip:
        """Overload it. Adds the overtones that let a small speaker suggest a sound it cannot play."""
        level = np.sqrt((self.samples**2).mean()) + 1e-12
        pushed = np.tanh(self.samples / level * amount)
        return self._new(pushed * level / (np.sqrt((pushed**2).mean()) + 1e-12))

    def reverse(self) -> Clip:
        return self._new(self.samples[::-1])

    # --- place ----------------------------------------------------------------

    def pan(self, position: float) -> Clip:
        """-1 is left, 0 is the middle, 1 is right."""
        angle = (position + 1) * np.pi / 4
        return self._new(self.samples * np.array([np.cos(angle), np.sin(angle)]) * np.sqrt(2))

    def width(self, amount: float) -> Clip:
        """0 is one point, 1 is as recorded, 1.5 is wider than the screen."""
        middle = self.samples.mean(1, keepdims=True)
        return self._new(middle + (self.samples - middle) * amount)

    def room(self, name: str, wet: float = 0.4) -> Clip:
        """Put it in a place from ROOMS. The tail is added after the end."""
        impulse = _impulse(name)
        dry = np.pad(self.samples, ((0, len(impulse) - 1), (0, 0)))
        tail = np.stack([fftconvolve(self.samples[:, c], impulse[:, c]) for c in (0, 1)], 1)
        return self._new(dry * (1 - 0.35 * wet) + tail * wet)

    def heard(self, through: str) -> Clip:
        """What the listener's place does to it: one of PLACES."""
        return PLACES[through](self)

    # --- level ----------------------------------------------------------------

    def gain(self, decibels: float) -> Clip:
        return self._new(self.samples * gain(decibels))

    def at_loudness(self, lufs: float) -> Clip:
        return self.gain(lufs - self.loudness)

    def steady(self, amount: float = 0.5) -> Clip:
        """Bring soft and loud words closer together: 0 changes nothing, 1 makes them equal. For voices."""
        window = np.hanning(int(0.2 * SR))
        window /= window.sum()
        level = 10 * np.log10(np.maximum(fftconvolve((self.samples**2).mean(1), window, "same"), 1e-12))
        speaking = np.where(level > level.max() - 30)[0]
        wanted = np.clip((np.median(level[speaking]) - level[speaking]) * amount, -6, 6)
        change = np.interp(np.arange(len(level)), speaking, wanted)  # pauses glide from one word to the next
        return self._new(self.samples * gain(change)[:, None])

    def follow(self, leader: Clip, power: float = 1.5) -> Clip:
        """Rise and fall with another sound: grass with the wind, loose metal with the engine."""
        window = np.hanning(int(0.35 * SR))
        strength = np.sqrt(np.maximum(fftconvolve((leader.samples**2).mean(1), window / window.sum(), "same"), 0))
        strength = np.pad(strength, (0, max(0, len(self.samples) - len(strength))), mode="edge")[: len(self.samples)]
        shape = np.clip((strength / (np.percentile(strength, 95) + 1e-12)) ** power, 0, 1.5)
        return self._new(self.samples * shape[:, None])


# seconds for lows, mids and highs to die away by 60 dB, and the gap before the room answers
ROOMS = {
    "church": (5.6, 4.6, 1.2, 0.028),
    "hall": (2.6, 2.2, 1.0, 0.018),
    "corridor": (1.1, 1.5, 0.8, 0.006),  # metal: the middle rings longest
    "room": (0.35, 0.28, 0.16, 0.002),
    "valley": (1.6, 2.4, 0.5, 0.240),
}


@lru_cache
def _impulse(name: str) -> np.ndarray:
    """The answer of a place to a clap: noise that dies faster at high frequencies."""
    low, mid, high, gap = ROOMS[name]
    t = np.arange(int(max(low, mid) * 1.15 * SR)) / SR
    rng = np.random.default_rng(len(name) + int(1000 * mid))
    out = np.zeros((len(t), 2))
    edges = np.geomspace(40, 16_000, 15)
    for a, b in zip(edges[:-1], edges[1:]):
        centre = np.sqrt(a * b)
        decay = np.interp(np.log2(centre), np.log2([60, 700, 2500, 12_000]), [low, mid, 0.65 * mid, high])
        band = sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), rng.normal(size=(len(t), 2)), axis=0)
        out += band * np.exp(-6.908 * t / decay)[:, None] * (centre / 700) ** -0.15
    out *= np.clip(t / (0.01 * mid), 0, 1)[:, None] ** 0.7  # a large place takes time to answer
    out = np.pad(out, ((int(gap * SR), 0), (0, 0)))
    return out / np.sqrt((out**2).sum(0).mean())


PLACES = {
    "hull": lambda c: c.lowpass(170) + c.highpass(170).lowpass(900).gain(-16),
    "wall": lambda c: c.lowpass(350, 3),
    "helmet": lambda c: c.highpass(180).lowpass(3200).bell(900, 5).width(0.2).room("room", 0.35),
    "radio": lambda c: c.width(0).highpass(380, 4).lowpass(3000, 4).drive(2.0),
    "water": lambda c: c.lowpass(420, 3).width(0.4),
    "far": lambda c: c.lowpass(1800, 1).width(0.5).room("valley", 0.5),
}


def layers(*clips: Clip) -> Clip:
    return reduce(Clip.__add__, clips)


def load(name: str, start: float = 0.0, seconds: float | None = None) -> Clip:
    """A recording by name ('things/Outdoor AC Unit') or path, as 48 kHz stereo without rumble below hearing."""
    path, source = locate(name)
    samples, rate = soundfile.read(path, always_2d=True)
    samples = samples[:, :2] if samples.shape[1] > 1 else np.repeat(samples, 2, axis=1)
    if rate != SR:
        ratio = Fraction(SR, rate)
        samples = resample_poly(samples, ratio.numerator, ratio.denominator, axis=0)
    return Clip(samples.astype(np.float32), frozenset({source})).highpass(18).cut(start, seconds)
