"""Bảng dựng: phim là một danh sách Shot. Dùng chung cho mọi tập; storyboard.py của từng tập chỉ khai báo SHOTS.

Mỗi Shot lấy `frames` khung liên tiếp của một nguồn khung, bắt đầu từ khung `first`. Cùng một nguồn có thể dùng lại
nhiều lần với `first` khác nhau. Lời và chữ gắn vào cú máy theo giây tính từ đầu cú, được phép kéo sang cú sau."""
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

    @property
    def last(self):
        return self.first + self.frames - 1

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
