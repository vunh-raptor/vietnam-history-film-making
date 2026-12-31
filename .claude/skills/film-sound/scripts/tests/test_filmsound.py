"""Offline tests with made-up sounds: python3 -m pytest scripts/tests"""

import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from filmsound import SR, Clip, Film  # noqa: E402
from filmsound.clip import db, loudness  # noqa: E402
from filmsound.library import LIBRARIES, Source  # noqa: E402
from filmsound.meters import clicks  # noqa: E402

FREE = Source("things/hum", "CC0 (public domain)")
OWED = Source("ambience/storm", "CC BY", "digifishmusic", "https://example.org", must_credit=True)


def tone(hz: float, seconds: float, level: float = 0.1, source: Source = FREE) -> Clip:
    wave = level * np.sin(2 * np.pi * hz * np.arange(int(seconds * SR)) / SR)
    return Clip(np.stack([wave, wave], 1).astype(np.float32), frozenset({source}))


def noise(seconds: float, level: float = 0.05, seed: int = 0) -> Clip:
    samples = np.random.default_rng(seed).normal(0, level, (int(seconds * SR), 2))
    return Clip(samples.astype(np.float32), frozenset({FREE}))


def level(clip: Clip, start: float, end: float) -> float:
    return db(np.sqrt((clip.samples[int(start * SR) : int(end * SR)] ** 2).mean()))


def test_half_speed_is_an_octave_lower_and_twice_as_long():
    slow = tone(440, 6).pitch(-12)
    assert slow.seconds == pytest.approx(12, abs=0.01)
    assert slow.hums(1)[0][1] == "A3"


@pytest.mark.parametrize("target, expected", [("D3", "D3"), ("D", "D3")])
def test_tune_moves_the_hum_onto_the_note(target, expected):
    _, name, cents = (tone(141.3, 8) + noise(8, 0.002)).tune(target).hums(1)[0]
    assert name == expected and abs(cents) <= 5


def test_a_looped_hum_neither_dips_nor_clicks():
    looped = tone(146.8, 5).loop(30)
    steps = [level(looped, t, t + 0.25) for t in np.arange(0, 29.5, 0.25)]
    assert looped.seconds == pytest.approx(30, abs=0.01)
    assert max(steps) - min(steps) < 1.0
    assert clicks(looped.samples) == []


def test_follow_copies_the_movement_of_another_sound():
    leader = noise(4).fade(rise=4)
    follower = noise(4, seed=1).follow(leader)
    assert level(follower, 3, 4) - level(follower, 0.2, 1) > 12


def test_steady_halves_the_gap_between_loud_and_soft_words():
    words = noise(1, 0.2) + noise(1, 0.05, seed=2).after(1.5)
    even = words.steady(0.5)
    before = level(words, 0.2, 0.8) - level(words, 1.7, 2.3)
    after = level(even, 0.2, 0.8) - level(even, 1.7, 2.3)
    assert before == pytest.approx(12, abs=0.5) and after == pytest.approx(6, abs=1)


def test_silence_ends_everything_that_came_before(tmp_path):
    film = Film(10, scenes={"loud": 0, "empty": 4, "after": 6})
    film.add("roar", noise(10), at=0, lufs=-20)
    film.add("note", tone(220, 3), at=6, lufs=-30, stem="music")
    film.silence(4, 6)
    report = film.render(tmp_path)
    mix, _ = soundfile.read(tmp_path / "mix.wav")
    assert db(np.abs(mix[int(4.05 * SR) : 6 * SR - 1]).max()) < -60
    assert loudness(mix[int(6.2 * SR) : int(8.8 * SR)]) == pytest.approx(-30, abs=1.5)
    assert not any("silence" in note for note in report.notes)


def test_a_sound_may_not_start_inside_a_silence(tmp_path):
    film = Film(5, scenes={"all": 0})
    film.add("late", tone(220, 1), at=2.5)
    film.silence(2, 3)
    with pytest.raises(ValueError, match="inside the silence"):
        film.render(tmp_path)


def test_stems_add_up_to_the_mix_and_stay_under_the_ceiling(tmp_path):
    film = Film(6, scenes={"all": 0})
    film.add("hot", noise(6, 0.4), lufs=-8)
    film.add("music", tone(220, 6), lufs=-14, stem="music")
    report = film.render(tmp_path, loudness=-9)
    mix, _ = soundfile.read(tmp_path / "mix.wav")
    total = sum(soundfile.read(path)[0] for path in (tmp_path / "stems").glob("*.wav"))
    assert np.abs(mix - total).max() < 1e-5
    assert report.true_peak <= -1.4


def test_music_steps_back_while_someone_speaks(tmp_path):
    film = Film(12, scenes={"all": 0})
    film.add("voice", noise(3), at=4, lufs=-16, stem="voice")
    film.add("music", tone(220, 12), lufs=-20, stem="music")
    film.duck("music", -10)
    film.render(tmp_path)
    music, _ = soundfile.read(tmp_path / "stems" / "music.wav")
    clip = Clip(music)
    assert level(clip, 1, 2) - level(clip, 5, 6) == pytest.approx(10, abs=0.5)


def test_credits_name_only_what_is_owed(tmp_path):
    film = Film(4, scenes={"all": 0})
    film.add("storm", tone(100, 4, source=OWED))
    film.add("hum", tone(200, 4))
    film.render(tmp_path)
    owed, _, rest = (tmp_path / "credits.txt").read_text(encoding="utf-8").partition("\n\n")
    assert "digifishmusic, CC BY" in owed and "hum" not in owed and "things/hum" in rest


def test_a_short_clip_is_refused_with_advice():
    with pytest.raises(ValueError, match=r"use loop\(8\)"):
        Film(10, scenes={"all": 0}).add("wind", noise(3), until=8)


def test_every_library_is_pinned_and_states_a_licence():
    for library in LIBRARIES.values():
        assert len(library.commit) == 40 and library.licence and library.url.startswith("https://github.com/")
