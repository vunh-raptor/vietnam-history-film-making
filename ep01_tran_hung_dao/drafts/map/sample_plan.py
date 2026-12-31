"""Hai đoạn mẫu có bản đồ: cú nào, bao lâu, lời đặt ở giây nào, phụ đề. Dùng chung cho hình (sample_cut.py) và tiếng (sample_mix.py)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
CUES, PARTS = json.load(open(f"{HERE}/cues.json", encoding="utf8")), json.load(open(f"{HERE}/parts.json", encoding="utf8"))
FPS = 24
BLACK = 1.0      # khoảng đen giữa hai mẫu
SHOTS = [      # (nguồn, khung đầu, số khung, giây trong phim hiện nay)
    ("tide_rising-bare", 1, 108, 105.8333), ("map/plan", 1, round(CUES["plan"]["seconds"] * FPS), None), ("general_waiting-back", 1, 120, 110.3333), ("general_waiting-hands", 60, 60, 115.3333), ("general_waiting-face", 84, 108, 117.8333),
    ("black", 1, round(BLACK * FPS), None),
    ("tattooed_ranks-row", 84, 60, 177.3333), ("fleet_at_sea-low", 1, 108, 179.8333), ("map/flight", 1, round(CUES["flight"]["seconds"] * FPS), None), ("royal_boat-watch", 1, 144, 186.8333), ("royal_boat-glance", 20, 84, 192.8333),
    ("iron_tip-hands", 58, 66, 196.3333), ("iron_tip-face", 124, 60, 199.0833), ("under_hull-sinking_tip", 1, 72, 201.5833)]
START, n = {}, 0
for source, first, frames, _ in SHOTS: START[source] = n / FPS; n += frames
TOTAL = n / FPS
END = lambda s: START[s] + next(f for q, _, f, _ in SHOTS if q == s) / FPS
length = lambda k: PARTS["single"][k][0]
SAY = {"B0": START["tide_rising-bare"] + .45}
for scene, name in (("plan", "map/plan"), ("flight", "map/flight")):
    for k in {p[3] for p in PARTS["scenes"][scene]}: SAY[k] = START[name] + CUES[scene]["S"][k]
SAY["B7"] = START["general_waiting-back"] - .30; SAY["B8"] = SAY["B7"] + length("B7") + .42
SAY["C1"] = START["fleet_at_sea-low"] + .40
SAY["C6"] = START["royal_boat-watch"] - .85; SAY["C7"] = SAY["C6"] + length("C6") + .42; SAY["C8"] = SAY["C7"] + length("C7") + .45; SAY["C9"] = START["iron_tip-face"] + .20
SUBS = sorted((SAY[k] + a, SAY[k] + b, text, k) for k in SAY for a, b, text in PARTS["single"][k][1])
if __name__ == "__main__":
    import sys; sys.stdout.reconfigure(encoding="utf8"); print({k: round(v, 2) for k, v in START.items()}, round(TOTAL, 2))
    last = 0
    for k, a in sorted(SAY.items(), key=lambda q: q[1]): print(f"{k:3s} {a:6.2f}–{a + length(k):6.2f}  cách câu trước {a - last:5.2f}"); last = a + length(k)
