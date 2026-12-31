# The kit

`from filmsound import Film, load, note, chord, melody, layers, find`. Everything is 48 kHz stereo. Every step returns a new `Clip`, so steps can be chained, and each clip remembers which recordings it came from, so the credits write themselves.

```python
from filmsound import Film, chord, load, melody

film = Film(20, scenes={"field": 0, "vacuum": 12})
wind = load("places/nature/wind.mp3", start=49, seconds=12)          # its gust peaks at 61 s, so here at 12 s
film.add("wind", wind, lufs=-29, until=12, rise=1.5)
film.add("strings", chord("strings", "D3 A3 F4", 7, attack=3).room("hall"), at=4, lufs=-31, stem="music")
film.silence(12, 14.5)
film.add("piano", melody("piano", "A4 - D5").room("church"), at=14.5, lufs=-32, stem="music")
print(film.render("out", loudness=-18))
```

## Getting sound
| Call | Gives |
|---|---|
| `load(name, start=0, seconds=None)` | a recording: a path, or `library/part of its file name` that matches exactly one file |
| `find("wind")`, `find("engine", folder="~/Sounds")` | a list of names |
| `note(instrument, "A4", seconds, attack, release, loud=False)` | one held note |
| `chord(instrument, "D3 A3 F4", seconds, attack, release, loud=False)` | notes together, spread from left to right |
| `melody(instrument, "A4 D5 - E4", step=1, hold=2.5, last=5)` | notes in turn; `-` is a rest |
| `layers(a, b, c)` or `a + b` | clips together, starting at the same moment |

**Libraries:** `ambience`, `places`, `things`, `instruments`, `orchestra`. `python3 -m filmsound libraries` describes them.

**Instruments:** `organ` (soft and pure, from C2) · `organ_full` (bright, from C4) · `organ_pedal` (rich, C1 to F#3) · `piano` · `harp` · `dan_tranh`, `dan_tranh_tremolo` · `glass` (D#5 to D6) · `bowed_vibes` · `violins`, `violas`, `cellos`, `basses`, each but the last also `_tremolo` · `horn`, `trombone`, `tuba`. **Groups** that give each note to the right player: `strings`, `strings_tremolo`, `brass`.

## Shaping: `clip.…`
| Step | Does |
|---|---|
| `cut(start, seconds)`, `after(seconds)`, `fade(rise, fall)` | take a part; wait before it; fade it |
| `loop(seconds)` | a bed longer than the recording, without audible repeats |
| `pitch(semitones)` | slower and lower or faster and higher, like tape; it changes the length |
| `stretch(factor)` | longer at the same pitch, smeared |
| `tune("D2")`, `tune("D")`, `hums()` | move its hum onto a note, or onto the nearest D; list its steady notes |
| `highpass(hz)`, `lowpass(hz)`, `bell(hz, dB, octaves)` | remove lows, remove highs, raise or lower a region |
| `drive(amount)` | overload: 1.5 is warm, 4 is rough |
| `pan(-1…1)`, `width(0…1.5)`, `reverse()` | place, spread, turn round |
| `room(name, wet)` | `church`, `hall`, `corridor`, `room`, `valley` |
| `heard(through)` | `hull`, `wall`, `helmet`, `radio`, `water`, `far` |
| `follow(other)` | rise and fall with another clip |
| `steady(amount)` | bring soft and loud words closer together; for voices |
| `gain(dB)`, `at_loudness(lufs)`, `.seconds`, `.loudness` | level and facts |

Balance the layers of one sound with `at_loudness` before adding them together, then set the whole with `lufs` in `film.add`.

## The film
| Call | Does |
|---|---|
| `Film(seconds, scenes={name: start})` | the timeline |
| `film.add(name, clip, at, lufs=, until=, rise=, fall=, volume=[(time, dB)], stem=)` | place a clip; `stem` is `effects`, `music` or `voice` |
| `film.silence(start, end)` | nothing from before is heard again, echoes included |
| `film.duck("music", -8)` | lower a stem while the voice speaks |
| `film.render(folder, loudness=)` | writes `mix.wav`, `stems/`, `credits.txt`, `report.txt`, and returns the report |

`lufs` is the clip's own loudness before its fades and `volume` move it. The stems add up exactly to the mix.

## Commands: `python3 -m filmsound …`
`libraries` · `find words [--listen] [--folder F] [--count N]` · `hear sound… [--scenes 0,9,17]` · `hums sound` · `spot video` · `join video mix.wav out.mp4`

## Limits
- Stereo only: no surround, no Atmos.
- `hear` knows nothing below 125 Hz, calls most low machines and some gusts "Vehicle", and confuses wind with surf. Read it as a hint.
- Rooms are computed, not measured. For a famous space, use a recorded impulse response in Resolve.
- Recordings stay in `~/.cache/filmsound`, or in `FILMSOUND_CACHE` if that is set.
