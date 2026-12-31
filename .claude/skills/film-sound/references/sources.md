# Where free sound comes from

Checked in December 2026. Licences change: open the page again before relying on one for a client or a film that earns money, and tell the person that this isn't legal advice.

## In the kit
| Library | Licence | For a film that earns money |
|---|---|---|
| `instruments`, [VCSL](https://github.com/sgossner/VCSL) | CC0 | yes, no credit |
| `orchestra`, [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) | CC0 | yes, no credit |
| `things`, [CC0 Public Domain Sounds](https://github.com/lavenderdotpet/CC0-Public-Domain-Sounds) | CC0. The kit opens only the packs that say so themselves | yes, no credit |
| `ambience`, [Blanket](https://github.com/rafaelmardojai/blanket/blob/master/SOUNDS_LICENSING.md) | one per file: wind, birds, boat, stream CC0; fireplace, night, coffee shop public domain; storm, rain, waves, city, train CC BY | yes; the CC BY ones need the line in `credits.txt` |
| `places`, [Moodist](https://github.com/remvze/moodist) | [Pixabay Content License](https://pixabay.com/service/license-summary/) or CC0; it doesn't say which file has which | yes inside a film, no credit; never pass the sound files on by themselves |

If a client needs every source proven, leave `places` out: it can't show where each file came from.

## Beyond the kit
| Source | Good for | Terms |
|---|---|---|
| [NASA Artemis audio](https://www.nasa.gov/artemisaudio) and [historical sounds](https://www.nasa.gov/historical-sounds/) | real launches, mission control, crews on the way to the Moon, Apollo | free with no further permission under NASA's media guidelines; never suggest that NASA endorses the film |
| [Freesound](https://freesound.org/help/faq) | almost anything small and specific | each file differs: filter to Creative Commons 0; "Attribution" needs a credit; never "NonCommercial" in a film that earns |
| [Sonniss GDC bundles](https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/) | professional impacts, vehicles, weather; many gigabytes | royalty-free, no credit, any number of projects; not to be resold as sounds or used to train AI |
| BBC Sound Effects | reference listening | personal, educational and research use only |

Downloads from these go in a folder, and `find --folder` searches it.

Good search words are physical: "air conditioner outdoor hum", not "spaceship ambience". "Breathing mask", "metal groan slow", "geiger", "servo motor", "heartbeat stethoscope".

## Making a sound with AI
For what nobody has recorded. We haven't tested any of these from this skill, so try one sound before planning around it.

- **Stable Audio 3 Small SFX**, on the person's own computer. Runs without a graphics card, makes up to two minutes. The [maker says](https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models) you own what it makes and may sell it under its Community License, which is for those earning under $1 million a year. Downloading it means accepting its terms on Hugging Face.
- **HunyuanVideo-Foley**: its licence shut out the EU, the UK and South Korea when we read it. That rules it out for a public video.
- **MMAudio, Woosh**: their weights were for non-commercial use only.

Ask for a real object, a place and a distance: "large industrial fan starting up in an empty concrete hall, recorded from the far end, no music". Then bend the result like any recording, run `hear` on it, and tell the person which sounds were generated: some platforms ask creators to declare that.

## Instruments to play in an editor
For someone who wants to write the music by hand in DaVinci Resolve or a music program: Spitfire Symphony Orchestra Discover (needs the free Kontakt Player) or BBC Symphony Orchestra Discover (lighter). Spitfire LABS was retired on 31 October 2026, so older tutorials that point to it are out of date.
