"""Chọn lượt đọc, cắt lặng hai đầu, đo giờ từng câu rồi xếp thành cảnh. Ghi trim/*.wav, cues.json (cho hình) và parts.json (cho tiếng, phụ đề)."""
import json, os, re, sys
import numpy as np, soundfile as sf
from lines import L
sys.stdout.reconfigure(encoding="utf8")
PICK = json.load(open("pick.json")) if os.path.exists("pick.json") else {}
os.makedirs("trim", exist_ok=True)


def quiet_runs(y, r, least):
    n = int(.01 * r); e = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, "same")); q = np.r_[0, (e < .035 * e.max()).astype(int), 0]; d = np.diff(q); return [(a, b) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if (b - a) / r > least]


def take(key):
    f = f"voice/{key}_t{PICK.get(key, 1)}.wav"; y, r = sf.read(f, dtype="float32"); y = y if y.ndim == 1 else y.mean(1)
    n = int(.01 * r); e = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, "same")); on = np.flatnonzero(e > .02 * e.max()); y = y[max(0, on[0] - int(.02 * r)):min(len(y), on[-1] + int(.12 * r))]
    for a, b in reversed([q for q in quiet_runs(y, r, .60) if q[0] > .2 * r and q[1] < len(y) - .2 * r]):      # nghỉ quá dài thì thu lại còn nửa giây
        cut, x = (b - a) - int(.50 * r), int(.02 * r); i = (a + b) // 2 - cut // 2; k = np.linspace(0, 1, x, dtype="f4"); y = np.r_[y[:i], y[i:i + x] * (1 - k) + y[i + cut:i + cut + x] * k, y[i + cut + x:]]
    sf.write(f"trim/{key}.wav", y, r, subtype="PCM_24"); return len(y) / r, [(a / r, b / r) for a, b in quiet_runs(y, r, .13) if a > .2 * r and b < len(y) - .2 * r]


def parts(key):
    """Phụ đề của một câu: [(giây đầu, giây cuối, chữ)], cắt ở chỗ người đọc nghỉ."""
    said, shown = L[key]; dur, gaps = take(key); bits = shown.split("|"); w = np.array([len(re.sub(r"[/“”]", " ", b).split()) + 6 * len(re.findall(r"\b1\d{3}\b", b)) for b in bits], float); want = np.cumsum(w)[:-1] / w.sum() * dur; cuts = []
    for t in want:
        g = [q for q in gaps if abs((q[0] + q[1]) / 2 - t) < .28 * dur and all(abs(q[0] - c[0]) > .05 for c in cuts)]; cuts.append(min(g, key=lambda q: abs((q[0] + q[1]) / 2 - t) - .9 * (q[1] - q[0])) if g else (t, t))
    cuts.sort(); a = [0.] + [c[1] for c in cuts]; b = [c[0] for c in cuts] + [dur]; return dur, list(zip(a, b, bits))


SCENES = {      # cảnh: (lặng đầu, [(câu, lặng sau câu)], lặng cuối)
    "plan": (.9, [("B1", .45), ("B2", .5), ("B3", .75), ("B4", .7), ("B5", .45), ("B6", 0.)], 1.1),
    "flight": (.7, [("C2", .55), ("C3", .5), ("C4", 1.1), ("C5", 0.)], 1.7),
    "campaign": (.5, [("A1", .4), ("A2", .4), ("A3", .5), ("A4", .5), ("A5", .45), ("A6", .5), ("A7", 0.)], .8)}
if __name__ == "__main__":
    cues, subs = {}, {}
    for name, (lead, seq, tail) in SCENES.items():
        t, S, E, P = lead, {}, {}, []
        for key, rest in seq:
            dur, bits = parts(key); S[key], E[key] = t, t + dur
            for i, (a, b, s) in enumerate(bits): P.append((round(t + a, 3), round(t + b, 3), s, key)); S[key + ("abcd"[i] if i else "")] = t + a; E[key + ("abcd"[i] if i else "")] = t + b
            E[key] = t + dur; t += dur + rest
        cues[name] = dict(seconds=round((t + tail) * 24) / 24, S={k: round(v, 3) for k, v in S.items()}, E={k: round(v, 3) for k, v in E.items()}); subs[name] = P; print(name, cues[name]["seconds"], "giây"); [print(f"   {a:6.2f}–{b:6.2f}  {s}") for a, b, s, _ in P]
    single = {k: parts(k) for k in L}; json.dump(cues, open("cues.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); json.dump(dict(scenes=subs, single={k: [v[0], v[1]] for k, v in single.items()}), open("parts.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print({k: round(v[0], 2) for k, v in single.items()})
