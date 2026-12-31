"""Mỗi tiếng của lời gốc được nghe ra với xác suất bao nhiêu (Whisper, ép theo lời gốc). python wordprob.py <thư mục> <want.json> → <tên>.prob.json"""
import glob, json, os, sys, subprocess
sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
folder, want = sys.argv[1], json.load(open(sys.argv[2], encoding="utf8"))
M = os.path.expanduser("~/vietnam-history-film-making/ep01_tran_hung_dao/audio/voice_models")
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8, download_root=M, local_files_only=True)
import tokenizers
spec = json.loads(model.hf_tokenizer.to_str()); merges = spec["model"]["merges"]
first = ["\u0120", "t"] if isinstance(merges[0], list) else "\u0120 t"  # tệp của mô hình thiếu mất phép ghép đầu tiên, nên mọi chữ bắt đầu bằng "t" bị tách sai
if merges[0] != first: merges.insert(0, first)
tok = Tokenizer(tokenizers.Tokenizer.from_str(json.dumps(spec)), model.model.is_multilingual, task="transcribe", language="vi")
def probs(audio, text):
    feat = model.feature_extractor(audio); n = min(feat.shape[-1], 3000); enc = model.encode(pad_or_trim(feat))
    ids = tok.encode(" " + text.strip())
    r = model.model.align(enc, tok.sot_sequence, [ids], n)[0]
    p = np.log(np.maximum(r.text_token_probs[:len(ids)], 1e-6))
    words, groups = tok.split_to_word_tokens(ids + [tok.eot]); out, k = [], 0
    for w, g in zip(words, groups):
        if k >= len(ids): break
        q = p[k:k + len(g)]; k += len(g); w = w.strip()
        if any(c.isalpha() for c in w): out.append((w, round(float(q.sum()), 3)))
    return out
if __name__ == "__main__":
    for f in sorted(glob.glob(folder + "/*.wav")):
        if os.path.exists(f[:-4] + ".prob.json"): continue
        key = os.path.basename(f)[:-4]; text = want[key.rsplit("_t", 1)[0]]
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
        out = probs(np.frombuffer(raw, "f4"), text); json.dump(out, open(f[:-4] + ".prob.json", "w", encoding="utf8"), ensure_ascii=False)
        low = [f"{w} {np.exp(p):.2f}" for w, p in out if p < np.log(.35)]
        print(f"{key:16s} tb {np.mean([p for _, p in out]):6.2f}  yếu: {', '.join(low)}")
