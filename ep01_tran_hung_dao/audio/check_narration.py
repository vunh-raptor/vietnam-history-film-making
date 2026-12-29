"""Kiểm lời đọc: cho Whisper (chạy tại máy) nghe lại rồi so với lời trong storyboard.py.

    python check_narration.py              nghe narration/*.wav
    python check_narration.py <thư mục>    nghe các giọng ứng viên đọc cùng câu mẫu"""
import difflib
import os
import re
import sys
import wave

import numpy as np
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from storyboard import SHOTS, spoken  # noqa: E402

GOOD = .93  # giống từ mức này trở lên thì coi như đọc đúng


def words(text):
    return re.sub(r"[^\w\s]", " ", text.lower()).split()


def at_16k(path):
    with wave.open(path) as w:
        rate, audio = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), "i2").astype("f4") / 32768
    step = int(np.gcd(rate, 16000))
    return resample_poly(audio, 16000 // step, rate // step).astype("f4")


def main():
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=6, download_root=HERE + "/voice_models")

    def compare(name, path, text):
        parts, _ = model.transcribe(at_16k(path), language="vi", beam_size=5)
        heard, wanted = words(" ".join(p.text for p in parts)), words(text)
        score = difflib.SequenceMatcher(None, wanted, heard).ratio()
        print(f"{name} {score:.2f}", "" if score > GOOD else f"| {' '.join(wanted)} | {' '.join(heard)}", flush=True)

    if len(sys.argv) > 1:
        from tts_voxcpm import SAMPLE
        for f in sorted(os.listdir(sys.argv[1])):
            compare(f, os.path.join(sys.argv[1], f), SAMPLE)
        return
    for key, line, _ in spoken(SHOTS):
        compare(key, f"{HERE}/narration/{key}.wav", line.spoken)


if __name__ == "__main__":
    main()
