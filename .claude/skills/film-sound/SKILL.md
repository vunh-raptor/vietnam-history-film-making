---
name: film-sound
description: Finds, shapes and mixes the whole sound of a film for someone who can't record or mix. Covers ambience, machines and engines, impacts, silence, original music, narration levels and the final mix, using free recordings and a tested Python kit, in the manner of Christopher Nolan's Interstellar and Oppenheimer. Use whenever someone wants sound, sound effects, sound design, ambience, music, a score, a mix or "cinematic" audio for a video, trailer, short, animation or render; has a silent clip; can't record sound; asks which sounds are free or safe for YouTube; or says a film sounds empty, flat, fake, muddy, too loud or too quiet.
---

# Film sound: real recordings, bent

The person brings a silent video, a shot list or an idea. They record nothing and mix nothing. They get back the film with its sound, separate voice, music and effects files, and a credits file.

**You can't hear.** The kit measures loudness, peaks, clicks and tuning, and a small model says what each sound resembles. That catches wrong files, hidden voices and a cabin that sounds like rain. It can't tell whether the film is moving. Say so once when you hand over, name the two or three moments to listen to, and never describe a sound as if you had heard it.

- `references/kit.md`: every function. Read it before writing a cue.
- `references/sources.md`: where else free sound comes from, and what each licence allows. Read it when the libraries lack something or the person asks about rights.
- `references/how-they-did-the-sound.md`: what the crews said they did, with sources.

Numbers marked * are starting values.

## 1. Set up
```bash
export PYTHONPATH="<this skill's folder>/scripts"
pip install soundfile pyloudnorm scipy pillow ai-edge-litert   # if pip refuses, add --break-system-packages
python3 -m filmsound libraries                                 # needs git and access to github.com
```
Joining sound and picture needs ffmpeg. Nothing is downloaded until a film uses it. If GitHub can't be reached, work from a folder of the person's own sounds and say so.

## 2. Read the picture
`python3 -m filmsound spot film.mp4` lists the cuts and saves one frame per shot. Look at that sheet. Slow fades aren't found: check the length of any shot that seems too long. With no video yet, take the times from the shot list.

Ask only for what you can't see: is there narration, and does the person have sounds of their own?

## 3. Decide before searching
One line: `This film sounds like <a place, a machine, a material>, because <reason>.` It chooses the main instrument and half the recordings. An organ says *Interstellar* at once: the example uses one to show the range, but a real film needs a voice of its own.

Then a sound map. Show it to the person before building anything longer than a minute.

| # | Shot | From | Whose ears | Leads | Behind it | Music | Loudness | Leaves by |
|---|---|---|---|---|---|---|---|---|
| 1 | field | 0 s | the man on the road | wind | dry stalks | one low note, four piano notes | quiet | a gust that peaks on the cut |
| 2 | cabin | 9 s | the pilot | a clock | a fan in tune with the music | two chords | quiet | the engine, 0.8 s early |
| 3 | hull | 17 s | the metal | the engine | clock, loose metal | everything | the summit | cut dead, echoes too |
| 4 | vacuum | 24 s | nobody | nothing | | one note after 2.9 s | none | |

1. **One thing leads a scene.** A voice, a sound or the music; the rest sit about 8 dB below*. Three layers are plenty.
2. **Hear from somewhere.** Inside a suit: breath and the body. In a cabin: the engine is behind a wall. Outside: nothing, unless it comes through metal the listener touches.
3. **Bend recordings; don't synthesise.** Half speed makes a thing sound twice as big. An air conditioner slowed down and overloaded is an engine, a waterfall is thrust, a stretched wine glass is weather.
4. **Spend loudness once.** One summit, quiet before it, silence after it. Hold back the lowest octave until then.
5. **Silence is a decision.** 1.5 to 3 s*, starting on the exact frame, with nothing left ringing. Then the smallest sound in the film.
6. **Rooms hum. Put the hum in the key of the music.** `tune("D3")` does it. Out of tune means something is wrong, so save that for when it is.
7. **Let sound arrive before the picture** by 0.3 to 1 s*, except at the one cut that must hit.
8. **Music says little.** One motif of four to six notes, long notes under it, unfinished until the end. No action drums, driving strings or loud brass: *Interstellar*'s composer took those out on purpose.
9. **A narrator wins every fight.** Write the sound around the sentences and put the big moments in the gaps.

## 4. Find and check
```bash
python3 -m filmsound find wind --listen            # length, loudness, hum, licence, what it resembles
python3 -m filmsound find engine --folder ~/Sounds # the person's own files
python3 -m filmsound hums "things/Outdoor AC Unit" # its steady notes
```
Check every recording with `--listen` or `hear` before using it, because names mislead: here "laboratory" is bubbling liquid, "submarine" is mostly music, and people are talking in "library".

Tested starting points:

| Need | Recording | Do |
|---|---|---|
| wind in the open | `places/nature/wind.mp3` | calm from 44 to 57 s, a broad gust from 58 to 62 s: start it so the gust lands on a cut |
| dry grass, crops | `things/Course Fabric 1`, `2`, `3` | `.highpass(1200)`, loop, `.follow(wind)` |
| cabin, lab, control room | `things/Computer Fan`, `things/Air Vent` | `.tune()` the fan; high-pass the vent |
| electronics | `things/EM Room Noise 1` | tune, high-pass, barely there |
| particles, radiation, static | `things/Computer Tower 4` | as it is, quiet |
| engine, from inside | `things/Outdoor AC Unit`, `places/waterfall` | unit tuned to A1 and A2, driven; waterfall `.pitch(-19).lowpass(700)` |
| loose metal under load | `things/Metal Rattling 1` | `.pitch(-5)`, loop, rise with the engine |
| time passing | `places/things/clock` | first tick at 0.665 s, then one a second |
| something huge struck | `orchestra/bdrum_fff_1`, `orchestra/gong_hit_ff.wav` | `.pitch(-7)` to `-12`, `.room("church")` |
| wide, unearthly weather | any `note(...)` | `.stretch(5)` |

The libraries have no breath, heartbeat, Geiger counter, robot or real rocket launch. Section 7 covers those.

## 5. Build, measure, fix
Copy `scripts/example_cue.py` into the project and rewrite it scene by scene: one function per scene, named layers, levels in LUFS.

| Starting levels* | LUFS |
|---|---|
| narration | -17 to -15 |
| a room, a field, a night | -36 to -29 |
| music under a scene | -34 to -28 |
| one close, small sound | -36 to -30 |
| engine and music at the summit, each | -18 to -15 |
| the first sound after silence | about -34 |
| whole film, in `render(loudness=...)` | -20 to -14: YouTube turns down what is louder and leaves the rest alone |

`render()` prints a report and says what to fix. Fix every line, or say why it stays. Then check each scene of the finished mix, and each stem that worries you:
```bash
python3 -m filmsound hear out/mix.wav --scenes 0,9,17,24,28.5,36
```
A scene that resembles something the picture doesn't show is wrong, however good the plan was. Change one layer at a time and look again.

With narration: `film.add("voice", load("narration.wav").highpass(80).steady(), at=2, lufs=-16, stem="voice")`, then `film.duck("music", -10)` and `film.duck("effects", -6)`*. The kit only needs a file, so a generated voice works as well as a recorded one; tell the person when a voice is generated.

## 6. Hand over
`python3 -m filmsound join film.mp4 out/mix.wav film-with-sound.mp4`, then send:
- the film with sound; the picture itself isn't re-encoded
- `stems/`, for changing one layer in DaVinci Resolve or any editor
- `credits.txt`; copy any "MUST BE CREDITED" lines into the reply

Say in one or two sentences what leads the film and where the summit and the silence are. Ask for headphones, and for one phone speaker.

## 7. When the libraries don't have it
In this order: the person's own folders; NASA's free mission audio, for launches, crews and mission control; Freesound filtered to CC0; the Sonniss bundles; a sound generator on the person's computer. Details and licences are in `references/sources.md`. This workspace often can't open those sites, so give the person the exact words to search for, ask for the file, and carry on with everything else meanwhile.

## 8. Traps we fell into
The checker, not a person, caught the first four. Treat them as warnings.
- Steady hiss over wind was taken for surf. Dry cloth that follows the gusts fared better.
- A whistling wind was taken for a siren.
- A low organ note under wind was taken for a motorboat. Strings weren't.
- Generated noise was taken for rain, when it was meant to be a cabin.
- Bass below 40 Hz eats the loudness everything else needs, and a phone won't play it. `drive()` adds overtones a phone can.
- Library file names can be an octave off. The kit's instruments are already corrected; check anything else with `hums`.
- A loop of a hum dips where the waves disagree. `loop()` lines them up; pasted copies don't.

## 9. Never
- Music, themes or famous sounds from the films, or anything "in the melody of" them. Take the manner, not the notes.
- Sound taken from a film, a song or a video site.
- Non-commercial sounds in anything that earns money or might.
- Trailer habits: braams, risers and whooshes on every cut, wall-to-wall drone.
- Sound travelling through a vacuum.
