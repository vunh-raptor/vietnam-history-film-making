"""Giọng kể bằng VoxCPM2 chạy tại máy: không gửi chữ ra ngoài, không bắt chước người thật (giọng do máy tạo theo mô tả).

    python tts_voxcpm.py candidates                     mọi giọng đọc thử cùng một câu -> voice_candidates/<giọng>_<hạt>.wav
    python tts_voxcpm.py read <giọng>_<hạt> [câu ...]   đọc lời trong storyboard.py -> narration/<câu>.wav và durations.json

Cần môi trường Python riêng có torch và voxcpm; trọng số tải sẵn (chạy không cần mạng)."""
import json
import os
import re
import sys
import wave

import numpy as np

os.environ.setdefault("HF_HUB_OFFLINE", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from storyboard import SHOTS, spoken  # noqa: E402

VOICES = {
    "1_deep_warm": "A mature Vietnamese man with a deep warm baritone voice, slow intimate storyteller, calm documentary narration, northern Vietnamese accent",
    "2_old_storyteller": "An old Vietnamese grandfather, gentle slightly husky low voice, telling an ancient legend by the fire, very slow, tender and proud",
    "3_soft_female": "A Vietnamese woman in her late thirties, soft low velvety voice, calm, poetic, tender, slow storyteller",
    "4_young_male": "A young Vietnamese man, clear sincere voice, quiet, emotional, close to the microphone, slow",
    "5_epic": "A Vietnamese man with a powerful resonant deep voice, epic film narrator, restrained, solemn, slow and proud",
}
SAMPLE = "Người Sài Gòn gọi tên ông mỗi ngày, để chỉ đường. Ít ai hỏi ông đang chỉ cái gì."
SYLLABLES_PER_SECOND = 3.1  # nhịp kể chậm
TRIES = 4


def load_model():
    import torch
    from huggingface_hub import snapshot_download
    from voxcpm import VoxCPM
    path = snapshot_download("openbmb/VoxCPM2", local_files_only=True)
    return torch, VoxCPM.from_pretrained(path, load_denoiser=False, optimize=False, device="cuda")


def trimmed(audio, rate, threshold=.012):
    """Cắt khoảng lặng hai đầu."""
    loud = np.where(np.abs(audio) > threshold * max(.2, np.abs(audio).max()))[0]
    return audio[max(0, loud[0] - int(.03 * rate)):loud[-1] + int(.12 * rate)] if len(loud) else audio


def save(path, audio, rate):
    audio = np.clip(audio / max(1e-4, np.abs(audio).max()) * .85, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((audio * 32767).astype("i2").tobytes())


def main():
    torch, model = load_model()
    rate = model.tts_model.sample_rate

    def speak(text, manner, seed, reference=None):
        torch.manual_seed(seed)
        audio = model.generate(text=f"({manner}){text}", reference_wav_path=reference, cfg_value=2.0, inference_timesteps=16)
        return trimmed(np.asarray(audio, "f4").ravel(), rate)

    if sys.argv[1] == "candidates":
        os.makedirs(HERE + "/voice_candidates", exist_ok=True)
        for name, manner in VOICES.items():
            for seed in (1, 2):
                save(f"{HERE}/voice_candidates/{name}_{seed}.wav", speak(SAMPLE, manner, seed), rate)
                print(name, seed, flush=True)
        return
    reference, only = f"{HERE}/voice_candidates/{sys.argv[2]}.wav", set(sys.argv[3:])
    os.makedirs(HERE + "/narration", exist_ok=True)
    lengths_file = HERE + "/narration/durations.json"
    lengths = json.load(open(lengths_file)) if os.path.exists(lengths_file) else {}
    for key, line, room in spoken(SHOTS):
        if only and key not in only:
            continue
        text = line.spoken.strip(" “”").replace("“", "").replace("”", "")
        manner = "solemn, slow, quoting an old chronicle" if line.style == "Quote" else "warm, slow, intimate storyteller"
        syllables, best = len(re.findall(r"\w+", text)), None
        for attempt in range(1, TRIES + 1):  # chọn lần đọc gần nhịp kể nhất và không tràn sang câu sau
            audio = speak(text, manner, attempt * 7 + len(text), reference)
            seconds = len(audio) / rate
            score = abs(syllables / seconds - SYLLABLES_PER_SECOND) + 4 * max(0, seconds - room + .3)
            if best is None or score < best[0]:
                best = score, audio, seconds
            if score < .45:
                break
        save(f"{HERE}/narration/{key}.wav", best[1], rate)
        lengths[key] = round(best[2], 2)
        json.dump(lengths, open(lengths_file, "w"))
        print(f"{key} {best[2]:.2f} s / {room:.2f} s", "TRÀN" if best[2] > room - .3 else "", flush=True)


if __name__ == "__main__":
    main()
