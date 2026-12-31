"""Says what a sound resembles, for someone who can't listen: 'Wind 0.41, Rustle 0.12'.

Uses YAMNet, a small model by Google that knows 521 everyday sounds (Apache 2.0). It hears nothing below 125 Hz and
is a second opinion, not a judge: use it to catch wrong files, hidden voices, and a rain that was meant to be a room.
Needs `pip install ai-edge-litert`.
"""

from __future__ import annotations

import csv
from functools import lru_cache

import numpy as np
from scipy.signal import resample_poly

from .clip import SR, Clip
from .library import Library

MODEL = Library("ear", "https://github.com/Jaskaran197/YAMNET-Sound-Classification-python", "014bd43f1183ed9c9717d3048ac91c54098ab7ec",
                "the YAMNet model file and its list of sounds", "Apache 2.0", "Google")
WINDOW = 15_600  # samples at 16 kHz: a little under one second


@lru_cache
def _model():
    try:
        from ai_edge_litert.interpreter import Interpreter
    except ImportError:
        raise RuntimeError("to name sounds, first run: pip install ai-edge-litert") from None
    model, names = MODEL.fetch(["yamnet.tflite", "yamnet_class_map.csv"])
    interpreter = Interpreter(str(model))
    interpreter.allocate_tensors()
    with open(names, newline="", encoding="utf-8") as table:
        return interpreter, [row["display_name"] for row in csv.DictReader(table)]


def _scores(clip: Clip) -> np.ndarray:
    interpreter, _ = _model()
    taken, given = interpreter.get_input_details()[0]["index"], interpreter.get_output_details()[0]["index"]
    mono = resample_poly(clip.samples.mean(1), 1, SR // 16_000).astype(np.float32)
    mono = np.pad(mono, (0, max(0, WINDOW - len(mono))))
    mono *= 0.5 / max(np.abs(mono).max(), 1e-9)
    rows = []
    for a in range(0, len(mono) - WINDOW + 1, WINDOW // 2):
        interpreter.set_tensor(taken, mono[None, a : a + WINDOW])
        interpreter.invoke()
        rows.append(interpreter.get_tensor(given)[0].copy())
    return np.array(rows)


def resembles(clip: Clip, count: int = 5) -> list[tuple[str, float]]:
    """The likeliest names, averaged over the clip."""
    average = _scores(clip).mean(0)
    return [(_model()[1][k], round(float(average[k]), 2)) for k in np.argsort(average)[::-1][:count]]


def voices(clip: Clip) -> list[float]:
    """Seconds at which someone seems to be talking: a background recording should have none."""
    speech = _scores(clip)[:, _model()[1].index("Speech")]
    return [round(k * WINDOW / 2 / 16_000, 1) for k in np.where(speech > 0.35)[0]]
