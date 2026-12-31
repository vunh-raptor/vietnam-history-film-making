"""What a mixer reads off the meters: loudness, peaks, silence, clicks, and what a phone will lose."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

from .clip import SR, db, loudness

BLOCK = 1 << 19


def peaks(samples: np.ndarray) -> np.ndarray:
    """The true peak around every sample, found between the samples too."""
    out = np.empty(len(samples))
    for a in range(0, len(samples), BLOCK):
        left = min(a, 64)
        part = samples[a - left : a + BLOCK + 64]
        fine = np.abs(resample_poly(part, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)
        size = min(BLOCK, len(samples) - a)
        out[a : a + size] = fine[left : left + size]
    return out


def clicks(samples: np.ndarray, expected=()) -> list[float]:
    """Seconds where the wave jumps far more sharply than the sound around it, leaving out the cuts we made."""
    jump = np.abs(np.diff(samples, 2, axis=0)).max(1)
    around = np.sqrt(np.convolve(jump**2, np.ones(2400) / 2400, "same")) + 1e-5
    times = np.where((jump / around > 22) & (jump > 0.004))[0] / SR
    return sorted({round(float(t), 1) for t in times if all(abs(t - cut) > 0.03 for cut in expected)})


@dataclass
class Scene:
    name: str
    start: float
    end: float
    lufs: float
    peak: float
    phone_loss: float


@dataclass
class Report:
    scenes: list[Scene]
    lufs: float
    true_peak: float
    notes: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        lines = [f"{'scene':<14}{'from':>7}{'to':>7}{'LUFS':>8}{'peak dB':>9}{'lost on a phone':>17}"]
        for s in self.scenes:
            level = f"{s.lufs:8.1f}" if np.isfinite(s.lufs) else "  silent"
            loss = f"{max(s.phone_loss, 0):14.0f} dB" if np.isfinite(s.lufs) else " " * 17
            lines.append(f"{s.name:<14}{s.start:7.2f}{s.end:7.2f}{level}{s.peak:9.1f}{loss}")
        lines.append(f"whole film {self.lufs:.1f} LUFS, true peak {self.true_peak:.1f} dBTP")
        return "\n".join(lines + [f"- {note}" for note in self.notes or ["nothing to fix"]])


def measure(samples: np.ndarray, scenes: dict[str, tuple[float, float]], silences=()) -> Report:
    """Loudness scene by scene, with what needs fixing in plain words."""
    small_speaker = butter(4, 250, "high", fs=SR, output="sos")
    rows, notes = [], []
    for name, (a, b) in scenes.items():
        part = samples[int(a * SR) : int(b * SR)]
        level = loudness(part)
        loss = level - loudness(sosfilt(small_speaker, part, axis=0)) if np.isfinite(level) else 0.0
        rows.append(Scene(name, a, b, level, db(np.abs(part).max()), loss))
        if loss > 9:
            notes.append(f"{name}: mostly bass, so a phone loses {loss:.0f} dB. Add drive() or a layer above 250 Hz.")

    report = Report(rows, loudness(samples), db(peaks(samples).max()), notes)
    if report.true_peak > -1.0:
        notes.append(f"true peak {report.true_peak:.1f} dBTP: keep it at -1 or below, or the upload may distort.")
    if report.lufs > -13.5:
        notes.append(f"{report.lufs:.1f} LUFS: YouTube turns down anything above -14, so the extra loudness only costs contrast.")
    heard = [r.lufs for r in rows if np.isfinite(r.lufs)]
    if len(heard) > 2 and max(heard) - min(heard) < 10:
        notes.append(f"only {max(heard) - min(heard):.0f} dB between the quietest and loudest scene: make the quiet ones quieter.")
    for a, b in silences:
        inside = db(np.abs(samples[int((a + 0.05) * SR) : int(b * SR) - 1]).max())
        if inside > -60:
            notes.append(f"the silence at {a:g} s isn't silent: something reaches {inside:.0f} dB.")
    found = clicks(samples, [t for silence in silences for t in silence])
    if found:
        notes.append(f"possible clicks at {', '.join(f'{t:g}' for t in found[:12])} s: listen there.")
    left, right = samples[:, 0], samples[:, 1]
    if np.corrcoef(left, right)[0, 1] < -0.2:
        notes.append("left and right cancel each other: a phone or a single speaker will lose sounds. Use width(0.7).")
    return report


def voice_over_bed(voice: np.ndarray, bed: np.ndarray) -> float:
    """How many dB the voice stands above everything else while it speaks."""
    size = int(0.05 * SR)
    level = np.sqrt((voice[: len(voice) // size * size].reshape(-1, size, 2) ** 2).mean((1, 2)))
    speaking = np.repeat(level > 10 ** (-45 / 20), size)
    if not speaking.any():
        return float("inf")
    return loudness(voice[: len(speaking)][speaking]) - loudness(bed[: len(speaking)][speaking])
