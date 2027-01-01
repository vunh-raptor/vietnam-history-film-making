"""Bàn trộn: đặt từng lớp vào đúng giờ rồi cộng thẳng vào ba đường tiếng, để phim hơn năm phút chỉ tốn vài trăm MB bộ nhớ
(máy thường đang dựng hình cùng lúc). Phần đo, chặn đỉnh và ghi công nguồn thì dùng nguyên của kit film-sound."""
from dataclasses import dataclass, field, replace

import numpy as np
from filmsound import SR, Clip, Film
from filmsound.clip import gain, loudness
from filmsound.film import STEMS, Layer
from period_instruments import peak

EDGE = .006  # giây: cắt tiếng gọn mà không lách tách
CLEAR = 11  # lời kể nổi hơn nền chừng này dB
DEEPEST = -10  # nhưng không hạ nền quá mức này, kẻo tiếng trống đang ngân bị bóp nghẹt
IN_BATTLE = 8, -15  # hai số trên, riêng trong trận Bạch Đằng: trống to hơn nên phải nhường nhiều hơn khi có lời
SOFTER = 1  # ở cảnh lặng thì đọc khẽ hơn, nhiều nhất chừng này dB
LOUDER, THICKER = 2.0, 1.5  # trống trong trận Bạch Đằng: đỉnh sóng cao thêm mấy dB; thân tiếng dày lên bao nhiêu


@dataclass
class Mixer(Film):
    """flashes: những khoảng ký ức chớp về. Trong khoảng ấy mọi lớp đều câm, trừ lớp nào khai through=True; hết khoảng thì tiếng trở lại như cũ."""
    flashes: list[tuple[float, float]] = field(default_factory=list)
    battle: tuple[float, float] = (0., 0.)  # trong khoảng này mọi tiếng trống đánh to và dày hơn

    def __post_init__(self):
        self.mixed = {name: np.zeros((round(self.seconds * SR), 2), np.float32) for name in STEMS}

    def add(self, name, clip, at=0.0, *, through=False, **how):
        super().add(name, clip, at, **how)
        layer = self.layers.pop()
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

    def add_bus(self, name, clip):
        """Thêm một đường tiếng dài bằng cả phim, đã chỉnh to nhỏ xong. Nó chạy suốt, không theo những chỗ im bặt; trộn xong có tệp riêng trong stems/."""
        self.mixed[name] = clip.samples
        self.layers.append(Layer(name, Clip(np.zeros((0, 2), np.float32), clip.sources), 0., name, ()))

    def strike(self, name, clip, when, level, until=None, fall=0.0, **how):
        """Một tiếng ngắn, độ mạnh tính theo đỉnh sóng (dBFS). until: nếu lúc ấy nó còn ngân thì cho tắt."""
        if until is not None and when + clip.seconds > until:
            how |= dict(until=until, fall=fall)
        if "trống" in name and self.battle[0] <= when < self.battle[1]:
            clip, level = peak(clip, 0), level + LOUDER
            clip = clip._new(np.tanh(THICKER * clip.samples))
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
        bed = loudness(self.mixed["music"][under] + self.mixed["effects"][under])
        clear, deepest = IN_BATTLE if self.battle[0] <= when < self.battle[1] else (CLEAR, DEEPEST)
        lufs = float(np.clip(bed + clear + SOFTER, lufs - SOFTER, lufs))
        down = float(np.clip(lufs - clear - bed, deepest, 0))
        around = np.arange(round((when - .15) * SR), min(round((end + 1.2) * SR), round(self.seconds * SR)))
        curve = gain(down * np.interp(around / SR, [when - .15, when + .05, end - .2, end + 1.2], [0, 1, 1, 0]))[:, None].astype(np.float32)
        for stem in ("music", "effects"):
            self.mixed[stem][around[0]:around[-1] + 1] *= curve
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
