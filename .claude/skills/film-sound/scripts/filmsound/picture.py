"""What the sound needs from the picture: where the cuts are, what each shot shows, and joining the two. Needs ffmpeg."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path


def _run(program: str, *args: str) -> str:
    try:
        run = subprocess.run([program, "-hide_banner", *args], capture_output=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise RuntimeError(f"{program} is needed for this step: install ffmpeg") from None
    if run.returncode:
        raise RuntimeError(f"{program} failed: {run.stderr.strip()[-400:]}")
    return run.stdout


def seconds(file: str | Path) -> float:
    return float(_run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(file)))


def cuts(video: str | Path, sensitivity: float = 0.12) -> list[float]:
    """Film times at which the picture changes at once. Slow fades aren't found: check them by eye."""
    chain = f"scale=320:-2,select='gt(scene,{sensitivity})',metadata=print:file=-"
    out = _run("ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf", chain, "-f", "null", "-")
    return [round(float(t), 3) for t in re.findall(r"pts_time:([\d.]+)", out)]


def sheet(video: str | Path, starts: list[float], out: str | Path, columns: int = 4) -> None:
    """One frame from the middle of every shot, labelled with its times, so a silent film can be read at a glance."""
    from PIL import Image, ImageDraw

    ends = [*starts[1:], seconds(video)]
    size, bar = (480, 270), 26
    page = Image.new("RGB", (columns * size[0], -(-len(starts) // columns) * (size[1] + bar)), (24, 24, 24))
    draw = ImageDraw.Draw(page)
    for k, (a, b) in enumerate(zip(starts, ends)):
        frame = Path(f"{out}.frame.png")
        _run("ffmpeg", "-v", "error", "-y", "-ss", f"{(a + b) / 2:.3f}", "-i", str(video), "-frames:v", "1", str(frame))
        x, y = k % columns * size[0], k // columns * (size[1] + bar)
        with Image.open(frame) as picture:
            picture.thumbnail(size)
            page.paste(picture, (x + (size[0] - picture.width) // 2, y + bar))
        frame.unlink()
        draw.text((x + 8, y + 7), f"{k + 1}   {a:.2f} to {b:.2f} s   ({b - a:.1f} s)", fill=(235, 235, 235))
    page.save(out)


def join(video: str | Path, sound: str | Path, out: str | Path) -> None:
    """Lay the mix under the picture without touching the picture."""
    gap = seconds(video) - seconds(sound)
    if abs(gap) > 0.1:
        which = "longer" if gap > 0 else "shorter"
        raise ValueError(f"the picture is {abs(gap):.2f} s {which} than the sound: fix the film's length first")
    _run("ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(sound), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out))
