"""Whisper (chạy tại máy) nghe lại từng tệp: chữ nghe được, độ giống lời gốc, giờ của từng tiếng. python hear.py <thư mục> <lời gốc hoặc lines.json>"""
import difflib, glob, json, os, re, sys
sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
import numpy as np
from faster_whisper import WhisperModel
from scipy.io import wavfile
import subprocess
folder, want = sys.argv[1], sys.argv[2]
want = json.load(open(want, encoding="utf8")) if want.endswith(".json") else want
if isinstance(want, dict) and "text" in want: want = want["text"]
words = lambda t: re.sub(r"[^\w\s]", " ", t.lower()).split()
M = os.path.expanduser("~/vietnam-history-film-making/ep01_tran_hung_dao/audio/voice_models")
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8, download_root=M, local_files_only=True)
for f in sorted(glob.glob(folder + "/*.wav")):
    key = os.path.basename(f)[:-4]
    if os.path.exists(f[:-4] + ".json"): continue
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
    parts, _ = model.transcribe(np.frombuffer(raw, "f4"), language="vi", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    heard = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for p in parts for w in p.words]
    text = want if isinstance(want, str) else want[key.rsplit("_t", 1)[0]]
    a, b = words(text), words(" ".join(w for w, _, _ in heard))
    score = difflib.SequenceMatcher(None, a, b).ratio()
    json.dump(dict(score=round(score, 3), words=heard), open(f[:-4] + ".json", "w", encoding="utf8"), ensure_ascii=False)
    print(f"{key:24s} {score:.2f}", "" if score > .97 else "| " + " ".join(b))
