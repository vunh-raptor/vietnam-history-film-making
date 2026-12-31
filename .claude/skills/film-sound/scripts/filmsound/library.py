"""Free recorded sound: where it lives, what its licence asks, and how to get only the files a film uses.

Every library is a public git repository pinned to one commit. The list of files is read first (a few hundred
kilobytes); a recording is downloaded when something loads it.
"""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

CACHE = Path(os.environ.get("FILMSOUND_CACHE", Path.home() / ".cache" / "filmsound"))
NO_PROMPT = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}  # fail with a message instead of waiting for a password
AUDIO = (".wav", ".flac", ".ogg", ".mp3", ".aif", ".aiff")


@dataclass(frozen=True)
class Source:
    """One recording and what its licence asks for."""

    name: str
    licence: str
    author: str = ""
    link: str = ""
    must_credit: bool = False


@dataclass(frozen=True, eq=False)
class Library:
    """A repository of recordings. `only` keeps the folders that state their own licence."""

    key: str
    url: str
    commit: str
    about: str
    licence: str
    author: str = ""
    only: str = ""
    per_file: dict[str, Source] = field(default_factory=dict)

    @property
    def root(self) -> Path:
        return CACHE / self.key

    def _git(self, *args: str, stdin: str | None = None) -> str:
        command = ["git", "--literal-pathspecs", "-C", str(self.root), *args]
        try:
            run = subprocess.run(command, input=stdin, capture_output=True, encoding="utf-8", env=NO_PROMPT)
        except FileNotFoundError:
            raise RuntimeError("git is needed to fetch the free sound libraries") from None
        if run.returncode:
            raise RuntimeError(f"could not read the library '{self.key}': {run.stderr.strip()[-400:]}")
        return run.stdout

    def _open(self) -> None:
        if (self.root / ".git" / "ready").exists():
            return
        self.root.mkdir(parents=True, exist_ok=True)
        self._git("init", "-q")
        for name, value in {
            "remote.origin.url": self.url,
            "remote.origin.promisor": "true",
            "remote.origin.partialclonefilter": "blob:none",
            "gc.auto": "0",
        }.items():
            self._git("config", name, value)
        self._git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", self.commit)
        (self.root / ".git" / "ready").touch()

    @cached_property
    def paths(self) -> list[str]:
        """Every recording in the library, without downloading any of them."""
        self._open()
        names = self._git("ls-tree", "-r", "-z", "--name-only", self.commit).split("\0")
        return [n for n in names if n.lower().endswith(AUDIO) and re.search(self.only, n)]

    def fetch(self, paths: list[str]) -> list[Path]:
        self._open()
        missing = [p for p in paths if not (self.root / p).exists()]
        if missing:
            take = ("checkout", "-q", self.commit, "--pathspec-from-file=-", "--pathspec-file-nul")
            try:
                self._git(*take, stdin="\0".join(missing))
            except RuntimeError:  # git on Windows can download a file and only see it from the next command on
                self._git(*take, stdin="\0".join(missing))
        return [self.root / p for p in paths]

    def source(self, path: str) -> Source:
        special = self.per_file.get(Path(path).stem)
        return special or Source(f"{self.key}/{path}", self.licence, self.author, self.url)


def _freesound(name: str, licence: str, author: str, number: int, must_credit: bool = False) -> Source:
    return Source(f"ambience/{name}", licence, author, f"https://freesound.org/people/{author}/sounds/{number}/", must_credit)


LIBRARIES = {
    library.key: library
    for library in (
        Library("ambience", "https://github.com/rafaelmardojai/blanket", "88127f234de8471d5593dc482e2f2fddf1981045",
                "wind, storm, waves, stream, boat, night, fire: one licence per file",
                "see the file", only=r"sounds/(?!pink-noise|white-noise)", per_file={
                    "wind": _freesound("wind", "CC0 (public domain)", "felix.blume", 217506),
                    "birds": _freesound("birds", "CC0 (public domain)", "kvgarlic", 156826),
                    "boat": _freesound("boat", "CC0 (public domain)", "Falcet", 439365),
                    "stream": _freesound("stream", "CC0 (public domain)", "gluckose", 333987),
                    "storm": _freesound("storm", "CC BY", "digifishmusic", 41739, True),
                    "rain": _freesound("rain", "CC BY", "alex36917", 524605, True),
                    "waves": _freesound("waves", "CC BY", "Luftrum", 48412, True),
                    "city": _freesound("city", "CC BY", "gezortenplotz", 44796, True),
                    "train": _freesound("train", "CC BY 3.0", "SDLx", 259988, True),
                    "fireplace": Source("ambience/fireplace", "public domain", "ezwa", "https://soundbible.com/1543-Fireplace.html"),
                    "summer-night": Source("ambience/summer-night", "public domain", "Lisa Redfern",
                                           "https://soundbible.com/2083-Crickets-Chirping-At-Night.html"),
                    "coffee-shop": Source("ambience/coffee-shop", "public domain", "stephan",
                                          "https://soundbible.com/1664-Restaurant-Ambiance.html"),
                }),
        Library("places", "https://github.com/remvze/moodist", "11c0be2200116a3635880d600fd6953899cc51a3",
                "wind with gusts, rivers, waterfalls, rain, thunder, planes, trains, clocks, machines, crowds",
                "Pixabay Content License or CC0 (the library doesn't say which): fine inside a film, not to pass on as a sound file",
                only=r"sounds/(nature|rain|places|transport|things|urban|animals)/"),
        Library("things", "https://github.com/lavenderdotpet/CC0-Public-Domain-Sounds", "f2b6264f9ab89fabc266914c3654685d68c5a39b",
                "fans, vents, an outdoor air conditioner, electrical fields, mechanisms, metal, impacts, footsteps",
                "CC0 (public domain)", "Ben Burnes, rubberduck or Kenney (see the folder)",
                only=r"^(bb - |BB_Retail|Micro Pack|kenney_impact|sci-fi-sounds|[^/]*-(CC0|cc0)-)"),
        Library("instruments", "https://github.com/sgossner/VCSL", "7f9e4b50cf48d03092cbcb8091c77bc67cd81409",
                "pipe organs, pianos, wine glasses, bowed vibraphone, harps, đàn tranh, bells, drums, gongs",
                "CC0 (public domain)", "Versilian Studios"),
        Library("orchestra", "https://github.com/sgossner/VSCO-2-CE", "52ceb8232052f43e60090dbdccc6eff7d0252ac2",
                "string sections, solo strings, horn, trombone, tuba, woodwinds, timpani, cymbals, gongs",
                "CC0 (public domain)", "Versilian Studios"),
    )
}

# What a film calls a sound, and the words its recordists used. Each option is matched from the start of a word.
SYNONYMS = {
    "wind": r"wind(?!ow|shield) howling",
    "air": "vent fan(?!fare) furnace dehumidifier ac.unit",
    "room": "vent fan(?!fare) refridgerator furnace room.noise",
    "cabin": "vent computer.fan furnace airplane inside-a-train submarine",
    "engine": "ac.unit airplane dryer washing-machine loop.machine thruster engine",
    "rocket": "ac.unit waterfall thruster thunder airplane campfire fireplace",
    "electronics": "electromagnetic radio morse",
    "metal": "metal wrench ratchet clank anvil brake.drum",
    "tick": "clock ratchet click.button switch claves",
    "impact": "impact hit bang thud slam explosion cannon bass.drum bdrum",
    "water": "water wave river stream droplets bubbles",
    "fire": "fire(?!work) campfire",
    "steps": "footstep walk",
    "whoosh": "swish twirl whistle air_",
    "paper": "paper page book",
}


def _spoken(name: str) -> str:
    """'impactMetal_heavy' -> 'impact Metal_heavy', so that words can be told apart."""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)


def find(query: str, folder: str | Path | None = None) -> list[str]:
    """Names of recordings that match every word of `query`, in the free libraries or in a folder of your own."""
    if folder:
        names = sorted(str(p) for p in Path(folder).expanduser().rglob("*") if p.suffix.lower() in AUDIO)
    else:
        names = [f"{key}/{path}" for key, library in LIBRARIES.items() for path in library.paths]
    for word in query.lower().split():
        options = "|".join(SYNONYMS.get(word, re.escape(word)).split())
        wanted = re.compile(rf"(?<![a-z])({options})", re.IGNORECASE)
        names = [n for n in names if wanted.search(_spoken(n))]
    return names


def locate(name: str) -> tuple[Path, Source]:
    """The file behind a name: a path on this computer, or `library/part of the file name`."""
    local = Path(name).expanduser()
    if local.is_file():
        return local, Source(local.name, "your own file: check its licence")
    key, _, rest = name.partition("/")
    library = LIBRARIES.get(key)
    if library is None or not rest:
        raise LookupError(f"'{name}' is neither a file nor one of {', '.join(LIBRARIES)} followed by /name")
    wanted = rest.lower()
    matches = [p for p in library.paths if wanted in p.lower()]
    exact = [p for p in matches if wanted in (p.lower(), Path(p).name.lower(), Path(p).stem.lower())]
    choice = exact if len(exact) == 1 else matches
    if len(choice) != 1:
        found = "\n  ".join(f"{key}/{p}" for p in matches[:20]) or "nothing"
        raise LookupError(f"'{name}' should match one recording, but matches:\n  {found}")
    return library.fetch(choice)[0], library.source(choice[0])
