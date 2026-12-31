"""Tiếng của hai đoạn mẫu: nền có sẵn của phim cho các cảnh cũ, bản đồ thì dùng đúng trống, chiêng, tiếng vồ, tiếng nước của phim."""
import os, sys
from dataclasses import replace
from pathlib import Path
EP = os.path.expanduser("~/vietnam-history-film-making/ep01_tran_hung_dao"); sys.path[:0] = [EP + "/sound", EP]
import numpy as np, moments as m, score
from score import MUSIC, STREAM, WAVES, far, field_drum, gong, hum, roll, tune
from filmsound import layers
from filmsound.clip import SR, load
from foley import creak, hull_groans, mallet, oar
import mixer
from mixer import Mixer
mixer.CLEAR, mixer.DEEPEST = 14.5, -13      # đoạn mẫu có nhiều lời: nền lùi thêm cho rõ chữ
from period_instruments import bamboo, great_drum, peak
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import sample_plan as P
sys.stdout.reconfigure(encoding="utf8")
film = Mixer(P.TOTAL, {"mẫu 1: kế đánh": 0., "mẫu 2: năm 1285": P.START["tattooed_ranks-row"]})
old = {k: np.load(H.parent / "voice/mixcache" / f"{k}.npy", mmap_mode="r") for k in ("music", "effects")}


def keep(since, until, at, rise=.03, fall=.3):      # chép nguyên nền cũ của phim [since, until] vào giây at
    a, b, i = round(since * SR), round(until * SR), round(at * SR); n = min(b - a, len(film.mixed["music"]) - i); t = np.arange(n) / SR; env = (np.clip(t / rise, 0, 1) * np.clip((n / SR - t) / fall, 0, 1))[:, None].astype("f4")
    for k in old: film.mixed[k][i:i + n] += old[k][a:a + n] * env


f = {s: g for s, _, _, g in P.SHOTS}; st = P.START; bare, plan, gen, tat, sea, fly, boat = (st[k] for k in ("tide_rising-bare", "map/plan", "general_waiting-back", "tattooed_ranks-row", "fleet_at_sea-low", "map/flight", "royal_boat-watch"))
keep(f["tide_rising-bare"], f["tide_rising-bare"] + 5.3, bare, .3, .9); keep(f["general_waiting-back"] - .5, f["general_waiting-back"] + 12.0, gen - .5, .5, .5)
keep(f["tattooed_ranks-row"], f["fleet_at_sea-low"] + 4.5, tat, .02, .06); keep(f["royal_boat-watch"] - .30, f["under_hull-sinking_tip"] + 3.0, boat - .30, .25, .4)
far_drum = lambda k: far(great_drum, k % 3, .9)

# ---- bản đồ kế đánh
S, E = ({k: plan + v for k, v in P.CUES["plan"][q].items()} for q in "SE"); end = P.END("map/plan")
film.bed("nền chiêng", hum("F#1 C#2 F#2", 15), plan - .4, end + .5, -32, 1.5, .8, **MUSIC)
film.bed("nước sông", load(STREAM, 60, 30).lowpass(2600), plan - .2, end + .3, -39, .6, .6, volume=[(plan, -4), (S["B5"], -4), (S["B5"] + 1.3, 5), (S["B6"] - .1, 5), (S["B6"] + 1.4, -3)])
film.bed("nước rút", load(STREAM, 20, 12), S["B6"] - .1, S["B6"] + 2.2, -33, .3, 1.)
for k in range(12):
    w = plan + .55 + 1.9 * k
    if w < end - .2: film.strike("mõ con nước", bamboo(k % 3).room("valley", .16), w, -20, **MUSIC)
for i in range(3):      # ba bãi cọc, mỗi bãi mấy nhát vồ từ xa
    for j in range(5): film.strike("nhát vồ xa", far(mallet, (i + j) % 6, .3).pan((.35, .1, -.25)[i]), S["B3"] + .45 + .5 * i + .33 * j, -17 - j % 2 * 2)
for k, w in enumerate(np.arange(S["B5"] + 1.1, E["B5"] + .3, .55)): film.strike("thuyền nhỏ chèo", oar(k, .5).pan(.15), float(w), -28)
film.bed("thân tàu giặc", hull_groans(8, 5, .5).room("hall", .3), S["B5"] + 1.2, S["B6"] + .9, -37, 1.2, .3)
film.strike("thân tàu khựng lại", layers(field_drum(0, 1.0).pitch(-5), peak(creak(2.2, 1), -9)), S["B6"] + .95, -14)
roll(film, "trống phục binh", S["B6b"] - .1, E["B6"] + .25, (.40, .15), (-23, -13), [field_drum(k, .9) for k in range(4)], seed=31)
film.strike("nhát chốt", layers(field_drum(0, 1.0), field_drum(1, 1.0).pan(-.5)), E["B6"] + .34, -8, **MUSIC)

# ---- bản đồ năm 1285
S, E = ({k: fly + v for k, v in P.CUES["flight"][q].items()} for q in "SE"); end = P.END("map/flight")
film.bed("nền chiêng", hum("F#1 C#2", 8), fly - .1, end + .6, -30, .6, 1.2, volume=[(fly, 0), (S["C3b"], -3), (E["C4"], -1), (S["C5"], -4), (end, -5)], **MUSIC)
w, k = S["C2"] + .3, 0
while w < S["C3"] + 1.3:      # trống hành quân của giặc, nặng và đều
    film.strike("trống hành quân", far_drum(k).pan((-.25, .25)[k % 2]), w, (-21 if k % 2 == 0 else -25) - 5 * max(0., (w - E["C2"]) / 2.5), **MUSIC); w, k = w + .62, k + 1
film.strike("kinh thành mất", layers(field_drum(2, 1.0), field_drum(3, .9).pan(.4)), E["C2"] - .30, -9, **MUSIC); film.strike("chiêng, kinh thành mất", gong("A1", .7), E["C2"] - .30, -14, until=S["C3b"] + 1.5, fall=1.5, **MUSIC)
film.strike("một tiếng trống sau câu trả lời", layers(field_drum(0, 1.0), field_drum(1, 1.0).pan(-.4)), E["C4"] + .16, -7, **MUSIC); film.strike("chiêng sau câu trả lời", gong("F#1", .7), E["C4"] + .16, -13, until=S["C5"] + 2, fall=2, **MUSIC)
film.bed("biển đêm", load(WAVES, 60, 30).lowpass(2600), S["C5"] - .6, end + .5, -37, 1.2, .8)
for k, w in enumerate(np.arange(S["C5"] + .5, end + .2, .95)): film.strike("thuyền nhỏ chèo", oar(k, .5).pan(.2), float(w), -27)
for k, w in enumerate(np.arange(S["C5b"] + 1.6, end - .1, .46)): film.strike("trống giặc đuổi theo", far_drum(k).pan(-.3), float(w), -22 + (k % 2) * -3, **MUSIC)

# ---- lời kể, đặt sau cùng
for key, at in sorted(P.SAY.items(), key=lambda q: q[1]):
    v = replace(load(H / f"trim/{key}.wav"), sources=frozenset({score.NARRATOR})).highpass(70).steady(.3); down = film.speak(key, v, at, -24); print(f"{key} {at:.2f}–{at + v.seconds:.2f}  nền hạ {abs(down):.1f} dB")
a, b = round(st["black"] * SR), round(tat * SR); fade = np.clip((np.arange(a - SR // 2, b) - a + SR // 2) / (SR * .9), 0, 1)      # hết mẫu 1 thì tắt dần
for x in film.mixed.values(): x[a - SR // 2:b] *= (1 - fade)[:, None].astype("f4"); x[-round(.5 * SR):] *= np.linspace(1, 0, round(.5 * SR), dtype="f4")[:, None]
print(film.render(H / "sample/sound", loudness=-17.2))
