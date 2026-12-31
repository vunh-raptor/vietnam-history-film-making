"""A 45-second worked example: a field, a cabin, a hull under thrust, a vacuum, an idea, and the field again.

    python3 example_cue.py out/

Everything heard is a recording from the free libraries, bent to fit. The music is original.
"""

import sys

from filmsound import Clip, Film, chord, layers, load, melody, note

HERE, GONE = 24.0, 26.85  # the air is gone between these two

film = Film(45, scenes={"field": 0, "cabin": 9, "hull": 17, "vacuum": 24, "idea": 28.5, "field again": 36})
film.silence(HERE, GONE)


def crop(wind: Clip) -> Clip:
    """Dry stalks: three recordings of rough cloth, moved by the wind."""
    return layers(*(load(f"things/Course Fabric {k}").highpass(1200).loop(wind.seconds, cross=0.3, seed=k) for k in (1, 2, 3))).follow(wind)


def field() -> None:
    """One low note under real wind. The gust in the recording is placed so that it peaks on the cut."""
    wind = load("places/nature/wind.mp3", start=52.3, seconds=9.2)
    film.add("wind", wind, lufs=-30, until=9.02, rise=1.6, fall=0.05)
    film.add("crop", crop(wind), lufs=-48, until=9.02, rise=1.6, fall=0.05)
    organ = note("organ", "D2", 7.6, 3.5, 1.6).after(1.4) + chord("organ", "D3 A3", 4.6, 3.0, 1.6).gain(-4).after(4.4)
    film.add("organ, field", organ.room("church", 0.5), lufs=-34, stem="music")
    film.add("piano, field", melody("piano", "A4 D5 C5 E4").room("church", 0.4), at=4.0, lufs=-31, stem="music")


def cabin() -> None:
    """A computer fan and an air vent, tuned to the music. The engine is a long way behind the wall."""
    air = load("things/Computer Fan", seconds=9).tune("D3").gain(3) + load("things/Air Vent", seconds=9).highpass(300)
    film.add("cabin air", air, at=8.9, lufs=-35, until=17.03, rise=0.12, fall=0.05)
    current = load("things/EM Room Noise 1").tune("D").highpass(250).loop(8.1)
    film.add("instruments", current, at=8.95, lufs=-49, until=17.03, rise=0.5, fall=0.05)
    film.add("clock", load("places/things/clock", start=0.655, seconds=14.6).room("room", 0.3), at=8.99, lufs=-33,
             volume=[(9, 0), (17, 1), (23, 9)])  # one tick a second; the one due at 24 never comes
    organ = chord("organ", "A#2 F3 D4", 4.2, 1.8, 1.4) + chord("organ", "G2 A#3 D4", 4.4, 1.6, 1.6).after(3.9)
    film.add("organ, cabin", organ.room("church", 0.5), at=9.1, lufs=-32, stem="music")
    piano = melody("piano", "F4 A#4 A4 C4 D4 G4 F4 A3")
    film.add("piano, cabin", piano.room("church", 0.4), at=10.0, lufs=-31, stem="music")


def hull() -> None:
    """No engine was recorded. An outdoor air conditioner and a waterfall, shifted and overloaded, make one."""
    motor = load("things/Outdoor AC Unit", seconds=20)
    engine = motor.tune("A1").drive(1.6).at_loudness(-18) + motor.tune("A2").drive(1.5).at_loudness(-20)
    engine += load("places/waterfall", seconds=8).pitch(-19).lowpass(700).at_loudness(-20)
    climb = [(16.2, -26), (16.95, -17), (17.05, -8), (20.5, -5), (23.9, 0)]  # heard before it is seen
    film.add("engine", engine, at=16.2, lufs=-16, until=HERE, rise=0.6, volume=climb)
    shell = load("things/Metal Rattling 1").pitch(-5).highpass(140).loop(9, cross=0.8).width(1.4)
    film.add("shell", shell, at=17.0, lufs=-30, until=HERE, volume=[(17, -9), (24, 0)])
    drum = load("orchestra/bdrum_roll_long1", start=0.5).highpass(35)
    film.add("drum", drum, at=17.0, lufs=-25, stem="music", until=HERE, volume=[(17, -8), (24, 0)])

    organ = (chord("organ_pedal", "F1 F2 C3", 3.6, 0.6, 0.5) + chord("organ_full", "C4 F4 G4 A4", 3.6, 1.2, 0.5)
             + (chord("organ_pedal", "A1 A2 E3", 4.0, 0.4, 0.3) + chord("organ_full", "D4 E4 G4 A4", 4.0, 0.8, 0.3)).after(3.5))
    film.add("organ, hull", organ.room("church", 0.45), at=17.0, lufs=-17, stem="music", volume=[(17, -8), (20.5, -5), (23.9, 1)])
    high = chord("strings", "A4 D5 E5", 5.6, 4.5, 0.3)
    film.add("strings, hull", high.room("hall", 0.4), at=18.3, lufs=-24, stem="music", volume=[(18, -10), (23.9, 0)])


def vacuum() -> None:
    """Nothing, for almost three seconds. Then one note, as small as the figure."""
    film.add("one note", (note("piano", "D3", 6) + note("piano", "D2", 6).gain(2)).room("church", 0.35), at=26.9, lufs=-33, stem="music")


def idea() -> None:
    """D major for the first time. Wine glasses and bowed bars: sounds with no beginning."""
    glass = note("glass", "F#5", 6.0, 2.4, 2.2).pan(-0.5) + note("glass", "D6", 5.4, 2.8, 2.4).gain(-4).pan(0.5).after(0.7)
    glass += note("bowed_vibes", "A4", 5.6, 1.2, 2.4).gain(-1).after(1.2) + note("bowed_vibes", "E5", 4.0, 1.0, 2.2).gain(-6).after(3.4)
    film.add("glass", glass.room("church", 0.6), at=28.4, lufs=-31, stem="music")
    warm = chord("organ", "D2 D3 A3 F#4", 6.8, 2.6, 2.4) + chord("strings", "D3 A3 E4", 6.2, 3.2, 2.2).gain(1)
    film.add("organ, idea", warm.room("church", 0.5), at=28.5, lufs=-28, stem="music")
    film.add("piano, idea", melody("piano", "A4 D5 C#5 E4", last=4.5).room("church", 0.45), at=30.0, lufs=-27, stem="music")


def field_again() -> None:
    """The same place and the same recording, from a calmer minute. No one is there."""
    wind = load("places/nature/wind.mp3", start=44, seconds=10)
    film.add("wind, later", wind, at=35.2, lufs=-31, until=45, rise=1.2, fall=3.0)
    film.add("crop, later", crop(wind), at=35.2, lufs=-49, until=45, rise=1.2, fall=3.0)
    # an organ this low under wind is mistaken for a motor; strings are not
    film.add("strings, later", chord("strings", "D2 A3 D4", 5.6, 2.2, 2.8).room("church", 0.5), at=35.9, lufs=-34, stem="music")
    film.add("piano, later", melody("piano", "A4 D5", last=4.5).room("church", 0.45), at=38.0, lufs=-30, stem="music")


if __name__ == "__main__":
    for scene in (field, cabin, hull, vacuum, idea, field_again):
        scene()
    print(film.render(sys.argv[1] if len(sys.argv) > 1 else "out", loudness=-18))
