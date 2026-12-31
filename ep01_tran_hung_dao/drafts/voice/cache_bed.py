"""Trộn cả phim chưa có lời, cất ba đường tiếng lại để thử lời cho nhanh."""
import os, sys, pickle, time
EP = os.path.expanduser("~/vietnam-history-film-making/ep01_tran_hung_dao"); sys.path[:0] = [EP + "/sound", EP]
sys.stdout.reconfigure(encoding="utf8")
import numpy as np, score
from filmsound.clip import loudness, db, gain
from filmsound.film import _limiter
out = os.path.dirname(os.path.abspath(__file__)) + "/mixcache/"
t = time.time(); score.narration = lambda film: None
film = score.build()
for k, v in film.mixed.items(): np.save(out + k + ".npy", v)
pickle.dump(film.layers, open(out + "layers.pkl", "wb"))
mix = sum(film.mixed.values()); L = loudness(mix); print(f"xong sau {time.time()-t:.0f} giây; trộn thô {L:.2f} LUFS → nâng {-17.2-L:+.2f} dB")
