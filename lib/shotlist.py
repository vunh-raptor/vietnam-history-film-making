"""Bảng dựng: phim là một danh sách Shot. Dùng chung cho mọi tập; storyboard.py của từng tập chỉ khai báo SHOTS.

Mỗi Shot lấy `frames` khung liên tiếp của một nguồn khung, bắt đầu từ khung `first`. Cùng một nguồn có thể dùng lại
nhiều lần với `first` khác nhau. Lời và chữ gắn vào cú máy theo giây tính từ đầu cú, được phép kéo sang cú sau."""
import re
from dataclasses import dataclass, field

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


def reading_seconds(text):
    """Ước độ dài một câu theo nhịp đọc đo được của giọng kể; đọc xong thì thay bằng số thật."""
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
        spoken = re.sub(r"\b1\d{3}\b", read_year, re.sub("[“”]", "", text))
        length, parts, now = seconds or reading_seconds(spoken), wrap(text), at
        for i, part in enumerate(parts):
            share = length * len(part) / sum(map(len, parts))
            out.append(Line(round(now, 3), part, "Quote" if source else "Sub", "" if i else spoken, round(share, 3), source))
            now += share
        at += length + gap
    return out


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
    slow: float = 1.0  # kéo chậm: 2 là mỗi khung nguồn đứng hai khung phim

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
