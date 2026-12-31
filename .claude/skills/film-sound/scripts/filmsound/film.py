"""The timeline: put clips at film times, set levels by loudness, cut to silence, mix, and write everything out."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import soundfile
from scipy.ndimage import maximum_filter1d, minimum_filter1d
from scipy.signal import fftconvolve

from . import meters
from .clip import SR, Clip, gain
from .library import Source

STEMS = ("voice", "music", "effects")
CEILING = -1.5  # dBTP: leaves room for the compression that follows an upload
CUT = 0.012  # seconds: as sudden as a cut can be without a click
FLOOR = -86  # dBFS: silence that doesn't sound like a fault


@dataclass(frozen=True)
class Layer:
    name: str
    clip: Clip
    at: float
    stem: str
    volume: tuple[tuple[float, float], ...]


@dataclass
class Film:
    """`scenes` maps a name to its first second, in order."""

    seconds: float
    scenes: dict[str, float]
    layers: list[Layer] = field(default_factory=list)
    silences: list[tuple[float, float]] = field(default_factory=list)
    ducks: dict[str, float] = field(default_factory=dict)

    @property
    def spans(self) -> dict[str, tuple[float, float]]:
        starts = [*self.scenes.values(), self.seconds]
        return {name: (a, b) for name, a, b in zip(self.scenes, starts, starts[1:])}

    def add(self, name: str, clip: Clip, at: float = 0.0, *, lufs: float | None = None, until: float | None = None,
            rise: float = 0.0, fall: float = 0.0, volume: list[tuple[float, float]] | None = None, stem: str = "effects") -> None:
        """Place a clip.

        lufs    its loudness while it plays, before fades and volume
        until   film time at which it ends; `fall` finishes there
        volume  [(film time, dB), ...] moves the level; -60 dB is off
        """
        if stem not in STEMS:
            raise ValueError(f"'{name}': stem should be one of {', '.join(STEMS)}")
        if until is not None:
            if at + clip.seconds < until - 0.05:
                raise ValueError(f"'{name}' runs out at {at + clip.seconds:.2f} s, before {until:g}: use loop({until - at:g})")
            clip = clip.cut(0, until - at)
        if lufs is not None:
            clip = clip.at_loudness(lufs)
        self.layers.append(Layer(name, clip.fade(rise, fall), at, stem, tuple(volume or ())))

    def silence(self, start: float, end: float) -> None:
        """Nothing from before `start` is heard again, echoes included; sound may begin again at `end`."""
        self.silences.append((start, end))

    def duck(self, stem: str, decibels: float = -8.0) -> None:
        """Lower a stem while the voice speaks."""
        self.ducks[stem] = decibels

    # --- mixing ---------------------------------------------------------------

    def _placed(self, layer: Layer) -> tuple[int, np.ndarray]:
        start = round(layer.at * SR)
        samples = layer.clip.samples[: max(0, round(self.seconds * SR) - start)].copy()
        if layer.volume:
            times, levels = zip(*layer.volume)
            level = np.interp(layer.at + np.arange(len(samples)) / SR, times, levels)
            samples *= np.where(level <= -60, 0, gain(level))[:, None]
        for a, b in self.silences:
            if a <= layer.at < b:
                raise ValueError(f"'{layer.name}' starts at {layer.at:g} s, inside the silence from {a:g} to {b:g}")
            if layer.at < a:
                samples = samples[: max(0, round(a * SR) - start)]
                edge = min(len(samples), int(CUT * SR))
                if layer.at + layer.clip.seconds > a and edge:
                    samples[-edge:] *= np.cos(np.linspace(0, np.pi / 2, edge))[:, None] ** 2
        return start, samples

    def _stems(self) -> dict[str, np.ndarray]:
        stems = {name: np.zeros((round(self.seconds * SR), 2), np.float32) for name in STEMS}
        for layer in self.layers:
            start, samples = self._placed(layer)
            stems[layer.stem][start : start + len(samples)] += samples
        for name, decibels in self.ducks.items():
            stems[name] *= gain(decibels * _speaking(stems["voice"]))[:, None].astype(np.float32)
        return stems

    @property
    def credits(self) -> str:
        sources = sorted({s for layer in self.layers for s in layer.clip.sources}, key=lambda s: (not s.must_credit, s.licence, s.name))
        owed, free = [s for s in sources if s.must_credit], [s for s in sources if not s.must_credit]
        lines = ["MUST BE CREDITED (put these lines in the description)" if owed else "No sound in this film needs a credit."]
        lines += [f'"{Path(s.name).stem}" by {s.author}, {s.licence}, {s.link}, edited' for s in owed]
        for licence in dict.fromkeys(s.licence for s in free):
            lines += ["", licence] + [_line(s) for s in free if s.licence == licence]
        return "\n".join(lines) + "\n"

    def render(self, folder: str | Path, loudness: float | None = None) -> meters.Report:
        """Mix, then write mix.wav, one file per stem, credits.txt and report.txt. The stems add up to the mix."""
        folder = Path(folder)
        (folder / "stems").mkdir(parents=True, exist_ok=True)
        stems = self._stems()
        mix = sum(stems.values())
        push = gain(loudness - meters.loudness(mix)) if loudness is not None else 1.0
        curve = push * _limiter(mix * push)
        mix *= curve[:, None].astype(np.float32)
        rng = np.random.default_rng(0)
        for a, b in self.silences:
            quiet = slice(round(a * SR), round(b * SR))
            mix[quiet] += rng.normal(0, gain(FLOOR), mix[quiet].shape)
        soundfile.write(folder / "mix.wav", mix, SR, subtype="PCM_24")
        used = {layer.stem for layer in self.layers}
        for name in used:
            soundfile.write(folder / "stems" / f"{name}.wav", stems[name] * curve[:, None], SR, subtype="PCM_24")

        report = meters.measure(mix, self.spans, self.silences)
        squeezed = curve / push
        if squeezed.min() < gain(-4) or (squeezed < 0.99).mean() > 0.1:
            most = -20 * np.log10(squeezed.min())
            report.notes.append(f"the limiter works hard ({most:.0f} dB at most): lower the loudest layer instead.")
        if "voice" in used:
            margin = meters.voice_over_bed(stems["voice"], stems["music"] + stems["effects"])
            if margin < 10:
                report.notes.append(f"the voice is only {margin:.0f} dB above everything else: use duck(), or lower the bed.")
        (folder / "credits.txt").write_text(self.credits, encoding="utf-8")
        (folder / "report.txt").write_text(f"{report}\n", encoding="utf-8")
        return report


def _line(source: Source) -> str:
    return "  " + ", ".join(part for part in (source.name, source.author, source.link) if part)


def _speaking(voice: np.ndarray) -> np.ndarray:
    """1 while someone speaks, 0 otherwise, moving smoothly and a little ahead of the words."""
    power = np.convolve((voice**2).mean(1), np.ones(2400) / 2400, "same")
    active = maximum_filter1d((power > gain(-45) ** 2).astype(np.float32), int(0.9 * SR))
    shape = np.hanning(int(0.5 * SR))
    return np.clip(fftconvolve(active, shape / shape.sum(), "same"), 0, 1)


def _limiter(mix: np.ndarray, window: float = 0.09) -> np.ndarray:
    """A volume curve that turns down only the moments above the ceiling, starting before they arrive."""
    need = np.minimum(1, gain(CEILING) / np.maximum(meters.peaks(mix), 1e-9))
    size = int(window * SR) | 1
    shape = np.hanning(size + 2)[1:-1]
    return fftconvolve(np.pad(minimum_filter1d(need, size), size // 2, mode="edge"), shape / shape.sum(), "valid")
