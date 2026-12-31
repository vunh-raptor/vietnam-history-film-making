"""python3 -m filmsound <command>: the steps that don't need a script of their own."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from . import picture
from .clip import load
from .library import LIBRARIES, find, locate


def _describe(name: str, listen: bool) -> str:
    clip = load(name)
    facts = f"{clip.seconds:7.1f} s {clip.loudness:6.1f} LUFS"
    hum = clip.cut(0, 60).hums(1)
    facts += f"  hum {hum[0][1]:<3}" if hum else " " * 9
    if listen:
        from .ear import resembles, voices

        part = clip.cut(0, 60)
        facts += "  " + ", ".join(f"{label} {score}" for label, score in resembles(part, 3))
        talking = voices(part)
        if talking:
            facts += f"  ! perhaps someone talking at {', '.join(f'{t:g}' for t in talking[:6])} s"
    return facts


def show_find(args) -> None:
    names = find(" ".join(args.words), args.folder)
    print(f"{len(names)} found" if names else "nothing found: try the thing itself, such as 'fan' or 'metal', not the scene")
    for name in names[: args.count]:
        source = locate(name)[1] if args.listen else None
        print(f"{name}\n    {_describe(name, True)}  [{source.licence}]" if args.listen else name)
    if len(names) > args.count:
        print(f"... and {len(names) - args.count} more: add a word, or --count")


def show_libraries(args) -> None:
    for key, library in LIBRARIES.items():
        print(f"{key:<12} {len(library.paths):5} recordings: {library.about}\n{'':<13}{library.licence}. {library.url}")


def show_hear(args) -> None:
    for name in args.sounds:
        clip = load(name)
        if args.scenes:
            from .ear import resembles

            starts = [float(t) for t in args.scenes.split(",")]
            for a, b in zip(starts, [*starts[1:], clip.seconds]):
                part = clip.cut(a, b - a)
                heard = resembles(part, 5) if np.abs(part.samples).max() > 1e-3 else [("nothing", 1.0)]
                print(f"{a:7.2f} to {b:6.2f}  " + ", ".join(f"{label} {score}" for label, score in heard))
        else:
            print(f"{name}\n    {_describe(name, True)}")


def show_hums(args) -> None:
    found = load(args.sound).cut(0, 60).hums(6)
    for hz, note, cents in found:
        print(f"{hz:7.1f} Hz  {note} {cents:+d} cents")
    if not found:
        print("no steady note: nothing to tune")


def show_spot(args) -> None:
    starts = [0.0, *picture.cuts(args.video, args.sensitivity)]
    out = Path(args.video).with_name(Path(args.video).stem + "-shots.jpg") if args.out is None else Path(args.out)
    picture.sheet(args.video, starts, out)
    print(f"{len(starts)} shots, starting at: {', '.join(f'{t:g}' for t in starts)}")
    print(f"lasts {picture.seconds(args.video):.2f} s\nframes in {out}")


def show_join(args) -> None:
    picture.join(args.video, args.sound, args.out)
    print(f"written {args.out}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python3 -m filmsound", description=__doc__)
    commands = parser.add_subparsers(required=True)

    find_ = commands.add_parser("find", help="search the free libraries, or a folder of your own sounds")
    find_.add_argument("words", nargs="+")
    find_.add_argument("--folder", help="search this folder instead")
    find_.add_argument("--listen", action="store_true", help="fetch each one and say how long, how loud and what it resembles")
    find_.add_argument("--count", type=int, default=20)
    find_.set_defaults(run=show_find)

    libraries = commands.add_parser("libraries", help="what is in the free libraries, and their licences")
    libraries.set_defaults(run=show_libraries)

    hear = commands.add_parser("hear", help="say what recordings or a finished mix resemble")
    hear.add_argument("sounds", nargs="+")
    hear.add_argument("--scenes", help="starting seconds, such as 0,9,17: one answer for each scene")
    hear.set_defaults(run=show_hear)

    hums = commands.add_parser("hums", help="the steady notes in a recording, to tune it or the music")
    hums.add_argument("sound")
    hums.set_defaults(run=show_hums)

    spot = commands.add_parser("spot", help="find the cuts in a silent video and make a sheet of its shots")
    spot.add_argument("video")
    spot.add_argument("--out")
    spot.add_argument("--sensitivity", type=float, default=0.12, help="lower finds softer cuts (default 0.12)")
    spot.set_defaults(run=show_spot)

    join = commands.add_parser("join", help="lay a mix under a video")
    join.add_argument("video")
    join.add_argument("sound")
    join.add_argument("out")
    join.set_defaults(run=show_join)

    args = parser.parse_args()
    try:
        args.run(args)
    except (LookupError, ValueError, RuntimeError) as problem:
        sys.exit(f"{problem}")


if __name__ == "__main__":
    main()
