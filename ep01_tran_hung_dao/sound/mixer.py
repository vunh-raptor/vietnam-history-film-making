"""Bàn trộn: đặt từng lớp vào đúng giờ rồi cộng thẳng vào ba đường tiếng, để phim hơn năm phút chỉ tốn vài trăm MB bộ nhớ
(máy thường đang dựng hình cùng lúc). Phần đo, chặn đỉnh và ghi công nguồn thì dùng nguyên của kit film-sound."""
from dataclasses import dataclass, field, replace

import numpy as np
from filmsound import SR, Clip, Film
from filmsound.clip import gain, loudness
from filmsound.film import STEMS
from period_instruments import peak

EDGE = .006  # giây: cắt tiếng gọn mà không lách tách
CLEAR = 11  # lời kể nổi hơn nền chừng này dB
DEEPEST = -10  # nhưng không hạ nền quá mức này, kẻo tiếng trống đang ngân bị bóp nghẹt
SOFTER = 3  # ở cảnh lặng thì đọc khẽ hơn, nhiều nhất chừng này dB
OLD_TUNES = ("nền chiêng", "chiêng", "đàn tranh", "dây cầu ngân", "nốt trầm", "đoàn tàu hiện ra")  # nhạc cũ của phim: có bus nhạc nền thì thôi, kẻo hai bản nhạc hai giọng đá nhau


@dataclass
class Mixer(Film):
    """flashes: những khoảng ký ức chớp về. Trong khoảng ấy mọi lớp đều câm, trừ lớp nào khai through=True; hết khoảng thì tiếng trở lại như cũ."""
    flashes: list[tuple[float, float]] = field(default_factory=list)
    song: object = None  # bus nhạc nền (background.py), nếu có
    fights: list[tuple[float, float]] = field(default_factory=list)  # những khoảng trống trận được đánh to hơn
    harder: float = 0.0  # to hơn chừng này dB
    talk: list[tuple[float, float, float, float]] = field(default_factory=list)  # (từ, tới, lời nổi hơn nền mấy dB, lời đọc to thêm mấy dB); ngoài các khoảng này thì theo CLEAR
    bronze: int = 0  # nâng trống đồng mấy nửa cung cho hợp giọng nhạc nền

    def __post_init__(self):
        self.mixed = {name: np.zeros((round(self.seconds * SR), 2), np.float32) for name in STEMS}

    def add_bus(self, name):
        """Thêm một đường tiếng riêng; trộn xong có tệp riêng trong stems/."""
        self.mixed[name] = np.zeros_like(self.mixed["music"])

    def add(self, name, clip, at=0.0, *, through=False, bus=None, **how):
        if self.song and name.startswith(OLD_TUNES):
            return
        super().add(name, clip, at, **how)
        layer = self.layers.pop()
        layer = replace(layer, stem=bus or layer.stem)
        start, samples = self._placed(layer)
        if start < 0:
            start, samples = 0, samples[-start:]
        for a, b in [] if through else self.flashes:
            i, j, edge = (round(a * SR) - start, round(b * SR) - start, int(EDGE * SR))
            if i < len(samples) and j > 0:
                k = np.arange(max(0, i - edge), min(len(samples), j + edge))
                samples[k] *= np.clip(np.maximum(i - k, k - j) / edge, 0, 1)[:, None]
        self.mixed[layer.stem][start:start + len(samples)] += samples
        self.layers.append(replace(layer, clip=Clip(np.zeros((0, 2), np.float32), layer.clip.sources)))

    def strike(self, name, clip, when, level, until=None, fall=0.0, **how):
        """Một tiếng ngắn, độ mạnh tính theo đỉnh sóng (dBFS). until: nếu lúc ấy nó còn ngân thì cho tắt."""
        if until is not None and when + clip.seconds > until:
            how |= dict(until=until, fall=fall)
        if "trống" in name and "đồng" not in name and any(a <= when < b for a, b in self.fights):
            level += self.harder
        self.add(name, peak(clip, level), when, **how)

    def land(self, name, clip, when, level, **how):
        """Như strike, nhưng chỗ to nhất của tiếng rơi đúng vào giây ấy: cánh vỗ, tên bay, gió dồn."""
        power = np.convolve((clip.samples ** 2).mean(1), np.ones(960) / 960, "same")
        self.strike(name, clip, when - float(np.argmax(power)) / SR, level, **how)

    def bed(self, name, clip, start, end, lufs, rise=.5, fall=.5, **how):
        """Nền chạy suốt từ start tới end; clip ngắn hơn thì nối vòng."""
        long = end - start
        self.add(name, clip if clip.seconds >= long else clip.loop(long + .1, min(2.0, clip.seconds / 5)), start, until=end, lufs=lufs, rise=rise, fall=fall, **how)

    def speak(self, name, clip, when, lufs):
        """Đặt một câu đọc, rồi hạ nhạc và tiếng động dưới nó vừa đủ để lời nổi hơn nền CLEAR dB. Cảnh lặng thì nền để nguyên, và lời cũng khẽ theo.
        Nền hạ sát ngay trước tiếng đầu, nên nhát trống rơi trước câu vẫn còn nguyên sức. Gọi sau khi mọi lớp khác đã đặt xong."""
        end = when + clip.seconds
        under = slice(round(when * SR), round(end * SR))
        clear, lift = next(((c, up) for a, b, c, up in self.talk if a <= when < b), (CLEAR, 0))
        lufs += lift
        bed = loudness(sum(samples[under] for stem, samples in self.mixed.items() if stem != "voice"))
        lufs = float(np.clip(bed + clear + SOFTER, lufs - SOFTER, lufs))
        down = float(np.clip(lufs - clear - bed, DEEPEST, 0))
        more = float(np.clip(lufs - clear - bed - down, DEEPEST, 0))  # vẫn còn to thì nhạc và trống nhường thêm, tiếng động để nguyên
        around = np.arange(round((when - .15) * SR), min(round((end + 1.2) * SR), round(self.seconds * SR)))
        dip = np.interp(around / SR, [when - .15, when + .05, end - .2, end + 1.2], [0, 1, 1, 0])
        for stem in self.mixed.keys() - {"voice"}:
            self.mixed[stem][around[0]:around[-1] + 1] *= gain((down + more * (stem != "effects")) * dip)[:, None].astype(np.float32)
        self.add(name, clip, when, lufs=lufs, stem="voice")
        return down

    def excerpt(self, start, end):
        """Riêng một đoạn của phim, để nghe và đo thử cho nhanh."""
        inside = lambda spans: [(max(a, start) - start, min(b, end) - start) for a, b in spans if a < end and b > start]
        part = Mixer(end - start, {name: when - start for name, when in self.scenes.items() if start <= when < end}, silences=inside(self.silences))
        part.mixed = {name: samples[round(start * SR):round(end * SR)] for name, samples in self.mixed.items()}
        part.layers = self.layers
        return part

    def _stems(self):
        return self.mixed
