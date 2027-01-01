"""Bảng dựng: phim là một danh sách Shot. Dùng chung cho mọi tập; storyboard.py của từng tập chỉ khai báo SHOTS.

Mỗi Shot lấy `frames` khung liên tiếp của một nguồn khung, bắt đầu từ khung `first`. Cùng một nguồn có thể dùng lại
nhiều lần với `first` khác nhau. Lời và chữ gắn vào cú máy theo giây tính từ đầu cú, được phép kéo sang cú sau."""
import json
import os
import re
from dataclasses import dataclass, field, replace

FPS = 24
SECONDS_PER_SYLLABLE = .29  # giọng kể chậm; thay bằng độ dài thật khi đã thu lời


@dataclass(frozen=True)
class Line:
    at: float
    text: str  # chữ trên hình, "/" là xuống dòng
    style: str  # Sub, Quote, Loc, Mark, Title, Card, Cred
    spoken: str = ""  # lời đọc; rỗng nếu chỉ hiện chữ
    seconds: float = 0.0  # thời gian hiện; 0 = theo lời đọc
    source: str = ""
    note: str = ""  # dòng nhỏ nằm dưới
    spot: str = "top left"  # Loc: góc hình đặt chữ, top/bottom left/right; Mark: tên điểm trong labels.json
    dark: bool = False  # chữ sẫm, khi sau chữ là trời sáng

    @property
    def shown(self):
        """Toàn bộ chữ người xem thấy, gộp một dòng."""
        return f"{self.text.replace('/', ' ')} {'' if self.style == 'Mark' else self.note}".strip()

    @property
    def length(self):
        return self.seconds or len(self.spoken.split()) * SECONDS_PER_SYLLABLE + .6


def say(at, text, spoken=None):
    """Lời kể, hiện kèm phụ đề."""
    return Line(at, text, "Sub", (spoken or text).replace("/", " "))


def quote(at, text, source, spoken=None):
    """Câu trích từ sử, ghi nguồn trên hình."""
    return Line(at, text, "Quote", (spoken or text).replace("/", " ").strip("“” "), 0.0, source)


DIGITS = "không một hai ba bốn năm sáu bảy tám chín".split()


def read_year(match):
    """1285 → một nghìn hai trăm tám mươi lăm."""
    thousands, hundreds, tens, ones = (int(c) for c in match[0])
    out = [DIGITS[thousands], "nghìn", DIGITS[hundreds], "trăm"]
    if tens:
        out += ["mười"] if tens == 1 else [DIGITS[tens], "mươi"]
    elif ones:
        out.append("linh")
    if ones:
        out.append("lăm" if ones == 5 and tens else "mốt" if ones == 1 and tens > 1 else DIGITS[ones])
    return " ".join(out)


MEASURED = {}  # {câu đọc: số giây đo từ tệp tiếng}
AFTER_VOICE = .2  # chữ còn nán lại chừng này sau khi tiếng dứt


def use_lengths(path):
    """Nạp độ dài thật do sound/lengths.py đo. Chưa có tệp thì mọi câu dùng số ước."""
    MEASURED.clear()
    if os.path.exists(path):
        with open(path, encoding="utf8") as f:
            MEASURED.update(json.load(f))


def reading_seconds(text):
    """Độ dài thật của câu nếu đã đo; chưa thì ước theo nhịp đọc của giọng kể."""
    if text in MEASURED:
        return MEASURED[text] + AFTER_VOICE
    return estimated_seconds(text)


def estimated_seconds(text):
    return len(re.findall(r"\w+", text)) / 4.6 + .28 * len(re.findall(r"[.,:;?!](?=\s)", text)) + .35


def wrap(text, width=42):
    """Tách một câu dài thành từng phụ đề, mỗi phụ đề nhiều nhất hai dòng, ngắt ở dấu câu nếu được."""
    pieces, now = [], ""
    for part in re.findall(r"\S.*?[.,:;?!]+[”]?(?=\s|$)|\S.*$", text):
        if now and (len(now) + len(part) + 1 > 2 * width - 8 or now[-1] in ".?!" and len(now) > width * .6):
            pieces.append(now)
            now = part
        else:
            now = f"{now} {part}".strip()
    pieces.append(now)
    out = []
    for piece in pieces:
        words = piece.split()
        if len(piece) > width:
            cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))) - 6 * (words[i - 1][-1] in ".,:;?!")
                      + 12 * (words[i - 1][0].isupper() and words[i][0].isupper()))  # đừng bẻ đôi tên riêng
            piece = " ".join(words[:cut]) + "/" + " ".join(words[cut:])
        out.append(piece)
    return out


def tell(at, *sentences, gap=.65, seconds=0.0):
    """Nhiều câu kể nối nhau, câu đầu ở giây `at`. Mỗi câu là chữ, hoặc (chữ, nguồn) nếu trích sử. Năm viết bằng số, máy đọc bằng chữ.
    Câu dài tự tách thành nhiều phụ đề, nhưng vẫn đọc liền một hơi."""
    out = []
    for sentence in sentences:
        text, source = sentence if isinstance(sentence, tuple) else (sentence, "")
        spoken = as_spoken(text)
        length, parts, now = seconds or reading_seconds(spoken), wrap(text), at
        for i, part in enumerate(parts):
            share = length * len(part) / sum(map(len, parts))
            out.append(Line(round(now, 3), part, "Quote" if source else "Sub", "" if i else spoken, round(share, 3), source))
            now += share
        at += length + gap
    return out


def as_spoken(text):
    """Chữ đưa cho máy đọc: bỏ ngoặc kép, năm viết bằng chữ."""
    return re.sub(r"\b1\d{3}\b", read_year, re.sub("[“”]", "", text))


def place(at, text, note="", seconds=3.4, spot="top left", dark=False):
    """Nơi chốn và năm, chỉ dùng khi vào một mạch hay một thời mới. note: dòng nhỏ bên dưới.

    Chọn góc nào của chính khung hình ấy đang trống và phẳng; góc ấy sáng thì dùng chữ sẫm, đừng viền chữ trắng."""
    return Line(at, text, "Loc", "", seconds, note=note, spot=spot, dark=dark)


def mark(at, text, point, seconds, small=False, side="right"):
    """Nhãn địa danh trên bản đồ, bám theo điểm `point` khi máy chuyển động. small: nhãn phụ, chữ nhỏ và mờ."""
    return Line(at, text, "Mark", "", seconds, note=f"{side} small" if small else side, spot=point)


def card(at, text, seconds, style="Card", note=""):
    return Line(at, text, style, "", seconds, note=note)


@dataclass(frozen=True)
class Shot:
    source: str  # nguồn khung: "<cảnh>-<góc máy>", "intro", "earth", "black"
    first: int = 1
    frames: int = 72
    strand: str = ""  # mạch: today, tide, life
    eyes: str = ""  # nhìn theo ai
    learns: str = ""  # người xem biết hoặc cảm thêm điều gì
    join: str = ""  # vì sao từ cú trước sang cú này
    lines: list = field(default_factory=list)
    fade_in: float = 0.0
    fade_out: float = 0.0
    flash: bool = False  # ký ức chớp về
    slow: float = 1.0  # kéo chậm: 2 là mỗi khung nguồn đứng hai khung phim; dưới 1 là chạy nhanh, edit.py nội suy giữa hai khung nguồn cho khỏi giật

    @property
    def wanted(self):
        """Khung nguồn cho từng khung phim."""
        return [self.first + int(i / self.slow) for i in range(self.frames)]

    @property
    def last(self):
        return self.wanted[-1]

    @property
    def seconds(self):
        return self.frames / FPS


def timeline(shots):
    """[(khung bắt đầu, Shot)] và tổng số khung."""
    start, out = 0, []
    for s in shots:
        out.append((start, s))
        start += s.frames
    return out, start


def spoken(shots):
    """[(tên tệp tiếng, Line, số giây được phép đọc)] cho mọi câu phải đọc, theo thứ tự phim."""
    times, total = timeline(shots)
    lines = [(start / FPS + l.at, f"{s.source}_{s.first:04d}_{i}", l) for start, s in times for i, l in enumerate(s.lines) if l.spoken]
    ends = [at for at, _, _ in lines[1:]] + [total / FPS]
    return [(key, line, end - at) for (at, key, line), end in zip(lines, ends)]


def needed(shots):
    """{nguồn: [(khung đầu, khung cuối), ...]} — chỉ những khung này phải dựng."""
    spans = {}
    for s in shots:
        spans.setdefault(s.source, []).append((s.first, s.last))
    merged = {}
    for source, parts in spans.items():
        out = []
        for a, b in sorted(parts):
            if out and a <= out[-1][1] + 1:
                out[-1] = (out[-1][0], max(b, out[-1][1]))
            else:
                out.append((a, b))
        merged[source] = out
    return merged


def sentences(shots):
    """[(giây bắt đầu, độ dài, câu đọc)] của cả phim. Câu tách thành nhiều phụ đề vẫn tính là một."""
    out = []
    for start, s in timeline(shots)[0]:
        for l in s.lines:
            if l.spoken:
                out.append([start / FPS + l.at, l.length, l.spoken])
            elif l.style in ("Sub", "Quote"):
                out[-1][1] += l.length
    return [tuple(x) for x in out]


def end_of_lines(lines):
    """Giây dứt câu kể cuối cùng, tính từ đầu cú máy."""
    return max(l.at + l.length for l in lines if l.style in ("Sub", "Quote"))


def settle(sections, breath=.15):
    """Đẩy lùi những câu bị câu trước đọc lấn sang. Trả về (các đoạn mới, [(câu, số giây bị lùi)])."""
    free, late, delay, out, start = 0., [], 0., [], 0
    for name, part in sections:
        shots = []
        for s in part:
            lines = []
            for l in s.lines:
                if l.style in ("Sub", "Quote"):
                    at = start / FPS + l.at
                    if l.spoken:
                        delay = max(0., free + breath - at)
                        if delay > .001:
                            late.append((l.spoken, delay))
                    free = at + delay + l.length
                    l = replace(l, at=round(l.at + delay, 3)) if delay > .001 else l
                lines.append(l)
            s = replace(s, lines=lines)
            if s.source.startswith("map-") and any(l.spoken for l in lines):  # bản đồ thì dài thêm được, khỏi dồn chỗ trễ sang cú sau
                s = replace(s, frames=s.frames + round(delay * FPS))
            shots.append(s)
            start += s.frames
        out.append((name, shots))
    return out, late
