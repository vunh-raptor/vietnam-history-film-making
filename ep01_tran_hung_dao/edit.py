"""Ghép phim tập 1 theo storyboard.py: hình, màu, chữ, tiếng.

    python edit.py draft [ra.mp4]                  1280×720, bản đồ và cú Trái Đất nét như bản cuối, cảnh khác chấm màu ở cỡ 960 cho nhanh;
                                                   cú nào chưa dựng khung thì ghép từ bản xem chuyển động, rồi tới ảnh thử
    python edit.py final [ra.mp4]                  1280×720 (hình 1280×536); thiếu khung là báo lỗi
    python edit.py draft --only tide_rising        chỉ ghép các cú có nguồn bắt đầu bằng chữ này (câm)
    python edit.py draft --from 30 --until 60      chỉ ghép các cú nằm trong khoảng giây này

Tiếng lấy từ render/sound/mix.wav, do scripts/sound.sh trộn ra. Đưa tệp khác thì --sound a.wav; muốn phim câm thì --sound none.
Khung hình: render/frames/<nguồn>/f_####.jpg. Đánh số theo nguồn, nên nhiều cú dùng chung một nguồn."""
import argparse
import bisect
import glob
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

EP = os.path.dirname(os.path.abspath(__file__))
os.chdir(EP)
sys.path[:0] = [EP, os.path.join(EP, "tools")]
import grade  # noqa: E402
import storyboard as board  # noqa: E402

FULL = (1280, 536)
QUICK = (960, 402)  # cỡ chấm màu của bản nháp cho các cảnh không phải bản đồ
MIX = "render/sound/mix.wav"
MOTION = "render/frames/motion"  # bản xem chuyển động cỡ nhỏ (tools/preview_motion.py), chỉ dùng cho bản nháp
WORKERS, BATCH = 8, 96


def numbered(folder):
    """{số khung: đường dẫn} của một thư mục khung hình."""
    if not os.path.isdir(folder):
        return {}
    return {int(m[1]): f"{folder}/{m[0]}" for m in (re.fullmatch(r"f_(\d+)\.jpg", f) for f in os.listdir(folder)) if m}


def stills(source):
    out = {}
    for f in glob.glob(f"render/stills/{source}_*.jpg"):
        m = re.fullmatch(re.escape(source) + r"_(\d{4})\.jpg", os.path.basename(f))
        if m:
            out[int(m[1])] = f.replace("\\", "/")
    return out


def graded(path, source, frame, size):
    """Đọc một khung, đưa về đúng cỡ hình rồi mới chấm màu (bản nháp chấm ở cỡ nhỏ nên nhanh gấp đôi)."""
    im = cv2.imread(path)
    if im.shape[1::-1] != size:
        im = cv2.resize(im, size, interpolation=cv2.INTER_AREA if im.shape[1] > size[0] else cv2.INTER_LANCZOS4)
    if source.startswith("map-"):  # bản đồ đã có màu cuối
        return im
    if source == "intro":
        return grade.opening(im, frame)
    if source == "ending":
        return grade.ending(im, frame)
    if source == "earth":
        return grade.orbit(im, frame)
    return grade.history(im, frame, source)


def nearest(keys, x):
    i = bisect.bisect_left(keys, x)
    return min(keys[max(0, i - 1):i + 1], key=lambda k: abs(k - x))


def between(a, b, k):
    """Khung nằm giữa hai khung nguồn liền nhau, k từ 0 (a) tới 1 (b): dời từng điểm theo chuyển động của nó, nên không nhòe đôi như trộn hai ảnh."""
    h, w = a.shape[:2]
    grey = [cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) for im in (a, b)]
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    y, x = np.mgrid[:h, :w].astype("f4")
    moved = []
    for im, go, far in ((a, flow.calc(*grey, None), k), (b, flow.calc(*grey[::-1], None), 1 - k)):
        moved.append(cv2.remap(im, x - far * go[..., 0], y - far * go[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    return cv2.addWeighted(moved[0], 1 - k, moved[1], k, 0)


def push_in(im, k):
    h, w = im.shape[:2]
    return cv2.warpAffine(im, np.float32([[k, 0, w / 2 * (1 - k)], [0, k, h / 2 * (1 - k)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Film:
    def __init__(self, final):
        self.final, self.size, self.missing = final, FULL, []

    def pictures(self, shot):
        """Từng khung của một cú máy, đã chấm màu, ở cỡ hình cuối."""
        self.size = FULL if self.final or shot.source == "earth" or shot.source.startswith("map-") else QUICK
        for im in self.drawn(shot):
            yield im if im.shape[1::-1] == FULL else cv2.resize(im, FULL, interpolation=cv2.INTER_CUBIC)

    def drawn(self, shot):
        w, h = self.size
        if shot.source == "black":
            for _ in range(shot.frames):
                yield np.zeros((h, w, 3), "u1")
            return
        frames = numbered(f"render/frames/{shot.source}")
        wanted = shot.wanted
        if not self.final and not frames.get(shot.first):
            frames = numbered(f"{MOTION}/{shot.source}") or frames
        have = [k for k in frames if shot.first - 2 <= k <= shot.last + 2]
        if len(have) >= (max(len(set(wanted)), shot.last - shot.first + 1) if self.final else len(set(wanted)) * .3):
            keys = sorted(have)
            if shot.slow < 1:
                yield from self.sped_up(shot, frames, keys)
                return
            pick = [nearest(keys, k) for k in wanted]
            with ThreadPoolExecutor(WORKERS) as pool:
                for a in range(0, len(pick), BATCH):  # đoạn mở đầu là một cú 80 giây: giữ hết trong bộ nhớ thì tốn vài GB
                    part = sorted(set(pick[a:a + BATCH]))
                    done = dict(zip(part, pool.map(lambda k: graded(frames[k], shot.source, k, self.size), part)))
                    for k in pick[a:a + BATCH]:
                        yield done[k]
            return
        assert not self.final, f"{shot.source} thiếu khung: có {len(have)}/{shot.frames} (cần {shot.first}–{shot.last})"
        self.missing.append(shot.source)
        yield from self.from_stills(shot)

    def sped_up(self, shot, frames, keys):
        """Cú máy chạy nhanh hơn lúc dựng: vị trí rơi vào giữa hai khung nguồn thì nội suy, bỏ bớt khung sẽ thấy giật."""
        spots = [min(max(shot.first + i / shot.slow, keys[0]), keys[-1]) for i in range(shot.frames)]
        pairs = []
        for x in spots:
            i = min(max(bisect.bisect_right(keys, x) - 1, 0), max(len(keys) - 2, 0))
            a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
            k = (x - a) / (b - a) if b > a else 0.
            pairs.append((a, b, k) if .02 < k < .98 and b - a <= 2 else (nearest(keys, x),) * 2 + (0.,))
        with ThreadPoolExecutor(WORKERS) as pool:
            for s in range(0, len(pairs), BATCH):
                part = pairs[s:s + BATCH]
                need = sorted({k for a, b, _ in part for k in (a, b)})
                done = dict(zip(need, pool.map(lambda k: graded(frames[k], shot.source, k, self.size), need)))
                yield from pool.map(lambda p: between(done[p[0]], done[p[1]], p[2]) if p[2] else done[p[0]], part)

    def from_stills(self, shot):
        """Bản nháp: ảnh thử gần nhất, đẩy vào rất nhẹ để giữ cảm giác thời gian."""
        w, h = self.size
        S = stills(shot.source)
        inside = sorted(k for k in S if shot.first - 6 <= k <= shot.last + 6) or ([nearest(sorted(S), shot.first)] if S else [])
        if not inside:
            im = np.zeros((h, w, 3), "u1")
            cv2.putText(im, f"{shot.source}: chua co hinh", (40, h // 2), 0, .8, (90, 90, 90), 2, cv2.LINE_AA)
            for _ in range(shot.frames):
                yield im
            return
        pics = {k: graded(S[k], shot.source, k, self.size) for k in inside}
        for i in range(shot.frames):
            yield push_in(pics[nearest(inside, shot.first + i / min(shot.slow, 1))], 1.01 + .03 * i / shot.frames)

    def shot(self, shot):
        """Thêm mờ dần đầu và cuối cú nếu có."""
        fade_in, fade_out = shot.fade_in * board.FPS, shot.fade_out * board.FPS
        for i, im in enumerate(self.pictures(shot)):
            k = min(1., (i + 1) / fade_in if fade_in else 1., (shot.frames - i) / fade_out if fade_out else 1.)
            yield im if k >= 1 else (im * (k * k * (3 - 2 * k))).astype("u1")


# ---------------------------------------------------------------- chữ
CORNER = {"top left": 7, "top right": 9, "bottom left": 1, "bottom right": 3}
BRONZE = r"\1c&H18202C&"  # nâu đen như đồng của tượng: chữ trên trời sáng


def clock(seconds):
    return f"{int(seconds // 3600)}:{int(seconds % 3600 // 60):02d}:{seconds % 60:05.2f}"


def map_marks(line, first, a, width, height, k):
    """Nhãn bám theo điểm trên bản đồ: mỗi khung một dòng chữ, mờ dần ở hai đầu. Vị trí do earth_descent.py ghi vào earth/labels.json."""
    with open("earth/labels.json", encoding="utf8") as f:
        track = json.load(f)[line.spot]
    side, small = line.note.split()[0], line.note.endswith("small")
    picture = width * 536 / 1280
    n = round(line.length * board.FPS)
    for i in range(n):
        j = first - 1 + round(line.at * board.FPS) + i
        if j >= len(track) or not track[j]:
            continue
        x, y = track[j][0] * width, (height - picture) / 2 + track[j][1] * picture
        fade = min(1., (i + 1) / 9, (n - i) / 9)
        alpha = round(255 * (1 - fade * (.62 if small else 1.)))
        dx, align = (15 * k, 4) if side == "right" else (-15 * k, 6)
        look = rf"\an{align}\pos({x + dx:.1f},{y:.1f})\fs{round((14 if small else 20) * k)}\bord{1.5 * k:.1f}\blur{2.2 * k:.1f}\3c&H2A160A&\alpha&H{alpha:02X}&\3a&H{max(alpha, 96):02X}&"
        t = a + i / board.FPS
        yield f"Dialogue: 0,{clock(max(0., t - .5 / board.FPS))},{clock(t + .5 / board.FPS)},Mark,,0,0,0,,{{{look}}}{line.text}"


def subtitles(times, total, width, height, path):
    """Phụ đề ASS. Cỡ chữ khai theo khung cao 540."""
    k = height / 540

    def style(name, font, size, color, bold, italic, align, margin_v, spacing=0., outline=1.2, margin_h=60):
        z = lambda v: round(v * k, 1)
        return (f"Style: {name},{font},{z(size)},{color},&H000000FF,&H00101010,&H80000000,{bold},{italic},0,0,100,100,{z(spacing)},0,1,"
                f"{z(outline)},0,{align},{int(z(margin_h))},{int(z(margin_h))},{int(z(margin_v))},1")

    styles = [
        style("Sub", "Segoe UI", 21, "&H00F2F2F2", 0, 0, 2, 9), style("Quote", "Cambria", 24, "&H00D8E6F0", 0, 1, 2, 7),
        style("Loc", "Segoe UI", 23, "&H00F2F2F2", 1, 0, 7, 86, 3, 0, 40), style("Title", "Cambria", 47, "&H0018202C", 0, 0, 4, 0, 6, 0, 596),
        style("Mark", "Segoe UI Semibold", 20, "&H00F2F2F2", 0, 0, 4, 0, .6, .7, 0),
        style("Card", "Cambria", 32, "&H00F2F2F2", 0, 0, 5, 0, 1, 0),
        style("Cred", "Segoe UI", 16, "&H00DDDDDD", 0, 0, 5, 0)]
    events = []
    for start, shot in times:
        for line in shot.lines:
            a = start / board.FPS + line.at
            if line.style == "Mark":
                events += map_marks(line, shot.first, a, width, height, k)
                continue
            text = line.text.replace("/", r"\N") + (rf"\N{{\fs{round(13 * k)}\i0}}{line.source}" if line.source else "")
            if line.style == "Loc":
                text = rf"{{\an{CORNER[line.spot]}{BRONZE if line.dark else ''}}}{text}"
            if line.note:
                gap = "" if line.style == "Loc" else rf"\N{{\fs{round(9 * k)}}}\h"
                *name, small = line.note.split("/")  # hai dòng thì dòng đầu là tên người, chữ lớn hơn
                text += "".join(rf"{gap}\N{{\fs{round(26 * k)}\b0\fsp{2 * k:.1f}}}{n}" for n in name) + rf"{gap}\N{{\fs{round(17 * k)}\b0\fsp{k:.1f}}}{small}"
            events.append(f"Dialogue: 0,{clock(a)},{clock(min(a + line.length, total / board.FPS - .04))},{line.style},,0,0,0,,{{\\fad(300,300)}}{text}")
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {width}\nPlayResY: {height}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, "
                "Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n" + "\n".join(styles)
                + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(events) + "\n")


def soundtrack(path, start):
    """Phần tiếng của lệnh ffmpeg, tính từ giây start của phim. Tệp không dài bằng phim là bản trộn cũ: thà để câm còn hơn lệch tiếng."""
    if path == "none":
        return ["-an"]
    if not os.path.exists(path):
        print(f"KHÔNG CÓ TIẾNG: chưa có {path}. Trộn bằng scripts/sound.sh", flush=True)
        return ["-an"]
    seconds = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
    film = board.timeline(board.SHOTS)[1] / board.FPS
    if abs(seconds - film) > .05:
        print(f"KHÔNG CÓ TIẾNG: {path} dài {seconds:.2f} giây, phim dài {film:.2f} giây. Trộn lại bằng scripts/sound.sh", flush=True)
        return ["-an"]
    return ["-ss", f"{start:.3f}", "-i", path, "-c:a", "aac", "-b:a", "256k"]


def main():
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=("draft", "final"))
    a.add_argument("out", nargs="?")
    a.add_argument("--sound", default=MIX)
    a.add_argument("--only")
    a.add_argument("--from", type=float, dest="since", default=0.)
    a.add_argument("--until", type=float, default=1e9)
    a = a.parse_args()
    final = a.mode == "final"
    (w, h), height = FULL, 720
    out = a.out or f"render/EP1_{a.mode}.mp4"
    shots = [s for s in board.SHOTS if not a.only or s.source.startswith(a.only)]
    times, total = board.timeline(shots)
    chosen = [(start, s) for start, s in times if start / board.FPS < a.until and (start + s.frames) / board.FPS > a.since]
    times, total = board.timeline([s for _, s in chosen])
    subtitles(times, total, w, height, "render/subtitles.ass")
    sound = soundtrack("none" if a.only else a.sound, chosen[0][0] / board.FPS)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(board.FPS), "-i", "-", *sound,
         "-vf", f"pad={w}:{height}:0:{(height - h) // 2}:black,ass=render/subtitles.ass,format=yuv420p", "-c:v", "libx264", "-crf", "17" if final else "19",
         "-preset", "slow" if final else "medium", "-t", f"{total / board.FPS:.3f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    film, n = Film(final), 0
    for start, shot in times:
        for im in film.shot(shot):
            ff.stdin.write(np.ascontiguousarray(im).tobytes())
            n += 1
        print(f"{start / board.FPS:6.1f} s  {shot.source}", flush=True)
    ff.stdin.close()
    assert ff.wait() == 0
    print(f"{out}: {n} khung, {n / board.FPS:.1f} giây; ghép từ ảnh thử: {len(film.missing)} cú")


if __name__ == "__main__":
    main()
