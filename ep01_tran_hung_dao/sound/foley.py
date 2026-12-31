"""Tiếng của tay người, gỗ, nước, tên, lửa: mọi thứ không phải nhạc cụ. Đều từ bản thu tự do, đổi tốc độ và chồng lớp, không tổng hợp.

Mỗi hàm trả về một Clip bắt đầu đúng lúc tiếng bắt đầu, để score.py đặt vào đúng khung hình."""
from functools import lru_cache

import numpy as np
from filmsound import SR, layers, load
from filmsound.clip import hertz, midi
from period_instruments import great_drum, hit, peak, ring, tranh

THINGS = "things/"
WATER = THINGS + "40-cc0-water-splash-slime-sfx/"  # chỉ dùng splash 02, 03, 04, 05, 11, 12, 13, 14: các bản 01, 06, 08, 15 nghe ra tiếng nứt vỡ, tiếng pháo


def scatter(clips, times, rng, spread=.8, loud=(-6, 0)):
    """Rải nhiều tiếng nhỏ theo thời gian, mỗi tiếng một chỗ và một độ mạnh khác nhau."""
    return layers(*(clips[int(rng.integers(len(clips)))].pan(float(rng.uniform(-spread, spread))).gain(float(rng.uniform(*loud))).after(float(t)) for t in times))


# ---------------------------------------------------------------- đóng cọc
@lru_cache(maxsize=None)
def mallet(take=0, drum=0.0):
    """Vồ gỗ nện đầu cọc cắm trong bùn. drum: 0 là tiếng gỗ, 1 là gần như tiếng trống: nhịp đóng cọc dần thành nhịp trống."""
    wood = peak(hit(THINGS + f"wood_hammer_0{1 + take % 2}", -6.5 + .4 * (take % 3)), -4) + peak(hit(THINGS + "impactPlank_medium_000", -7), -9)
    mud = peak(hit(THINGS + f"mud_{('15', '10', '06')[take % 3]}", -5).lowpass(2500), -15).after(.045)
    return peak(layers(wood.gain(-4 * drum), mud, great_drum(take, .9).gain(-16 + 14 * drum)), -4)


@lru_cache(maxsize=None)
def heave(take=0):
    """Tiếng "hự" của người vung vồ."""
    name, tone = (("grunt_05", -1), ("grunt_04", 1), ("grunt_05", -2.5))[take % 3]
    return peak(hit(THINGS + name, tone).lowpass(3500).highpass(110), -14)


@lru_cache(maxsize=None)
def mud_step(take=0):
    """Một bước chân ngập xuống bùn. Phần lớn bản thu "bùn" trong kho nghe ra tiếng lợn, nên lấy tiếng nhớt ướt làm chính."""
    wet = hit(WATER + f"slime_{(1, 4, 6, 9, 10)[take % 5]:02d}", -4)
    return peak(peak(wet.lowpass(3500), -4) + peak(hit(THINGS + f"mud_{(15, 10)[take % 2]}", -5).lowpass(1200), -8), -4)


# ---------------------------------------------------------------- hơi thở và tiếng thét
@lru_cache(maxsize=None)
def exhale(seconds=1.4):
    """Hơi thở ra của người hấp hối: một tiếng thở dài thật, kéo dài ra mà không hạ giọng."""
    sigh = load(THINGS + "human_06").width(.3)
    return peak(sigh.stretch(seconds / sigh.seconds, .10).lowpass(5000).highpass(200).fade(.2 * seconds, .5 * seconds), -20)


@lru_cache(maxsize=None)
def inhale(seconds=.8):
    """Hơi hít vào, ngắn và mỏng hơn hơi thở ra."""
    gasp = load(THINGS + "breath_02").width(.3)
    return peak(gasp.stretch(seconds / gasp.seconds, .10).lowpass(3200).highpass(300).fade(.35 * seconds, .35 * seconds), -25)


def glide(clip, start, end, seconds):
    """Đọc bản thu nhanh dần hoặc chậm dần để giọng trượt từ start tới end nửa cung."""
    speed = 2 ** (np.linspace(start, end, int(seconds * SR)) / 12)
    at = np.minimum(np.cumsum(speed), len(clip.samples) - 1)
    return clip._new(np.stack([np.interp(at, np.arange(len(clip.samples)), clip.samples[:, c]) for c in (0, 1)], 1))


VOICES = {"grunt_08": 234, "hurt_04": 286, "human_03": 615, "human_07": 511, "howl": 457, "ooh": 271, "hurt_03": 527}  # giọng đơn trong kho: cao độ đo được, Hz


@lru_cache(maxsize=None)
def shout(second=False, men=90, seed=12):
    """Cả hàng quân thét một tiếng: "Sát!", rồi (second) "Thát!". Kho không có bản thu nào như thế, nên dựng từ những giọng đơn:
    mỗi người một cao độ, vút lên theo dấu sắc rồi tắc lại, người trước người sau chừng một khung hình."""
    rng = np.random.default_rng(seed + second)
    length = .46 if second else .34
    takes = {name: load(THINGS + name) for name in VOICES}
    loudest = {name: float(np.argmax(np.convolve((v.samples ** 2).mean(1), np.ones(2400) / 2400, "same"))) / SR for name, v in takes.items()}
    parts = []
    for _ in range(men):
        name = list(VOICES)[int(rng.integers(len(VOICES)))]
        tone = 12 * np.log2(rng.normal(255, 38) / VOICES[name])
        long = length * float(rng.uniform(.8, 1.3))
        vowel = glide(takes[name].cut(max(0, loudest[name] - .06)), tone, tone + 4, long).fade(.02, .07)
        parts.append(peak(vowel, float(rng.uniform(-14, -8))).pan(float(rng.uniform(-.95, .95))).after(.05 + abs(float(rng.normal(0, .04)))))
    mouth = layers(*parts).bell(900, 8, .9).bell(1500, 7, .8).bell(2800, 5, .8).highpass(170)  # miệng mở chữ "a"
    hiss = load(THINGS + "sfx100v2_air_01").highpass(4200).cut(0, .10).fade(.03, .05)
    return peak(peak(mouth, -3) + peak(hiss.width(1.4), -23), -5)


# ---------------------------------------------------------------- thuyền và mái chèo
@lru_cache(maxsize=None)
def oar(take=0, near=1.0):
    """Một nhịp chèo: cọc chèo kêu, mái bổ xuống, nước xoáy theo, rồi nhỏ giọt."""
    knock = peak(hit(THINGS + ("bfh1_wood_hit_01", "bfh1_wood_hit_02", "wood_hit_09")[take % 3], -4), -16)
    entry = peak(hit(WATER + ("splash_14", "splash_02", "splash_04")[take % 3], -4), -9)
    pull = peak(load(WATER + "loop_water_01").pitch(-4).cut((.8, 1.2)[take % 2], 1.0).fade(.12, .7), -15)
    drip = peak(hit(WATER + "splash_12", 4).cut(0, .5), -24)
    return peak(layers(knock, entry.after(.10), pull.after(.16), drip.after(.95)).lowpass(2500 + 6000 * near, 1), -6)


@lru_cache(maxsize=None)
def many_oars(seed=0):
    """Cả trăm mái chèo bổ xuống gần như một lượt rồi cùng kéo nước. Không có tiếng cọc chèo: mười tiếng gỗ dồn vào nửa giây nghe ra máy đề."""
    rng = np.random.default_rng(seed)
    entries = [peak(hit(WATER + ("splash_14", "splash_04", "splash_02")[k % 3], float(rng.uniform(-7, -2))), -9) for k in range(6)]
    pull = layers(*(peak(load(WATER + "loop_water_01").pitch(-5 - k).cut(at, 1.1).fade(.2, .8), -12).pan((-.6, .6)[k]) for k, at in enumerate((.8, 1.2))))
    return peak(layers(scatter(entries, np.sort(rng.uniform(0, .4, 14)), rng, .95, (-7, 0)), pull.after(.15)), -6)


@lru_cache(maxsize=None)
def creak(seconds=1.4, take=0):
    """Gỗ thân tàu cọt kẹt: bản lề gỗ khô chạy chậm lại."""
    wood = hit(THINGS + ("sfx100v2_door_01", "wood_misc_04", "sfx100v2_door_05")[take % 3])
    return peak(wood.pitch(-12 * np.log2(max(1, seconds / wood.seconds))).highpass(60).fade(.03, .3 * seconds), -10)


@lru_cache(maxsize=None)
def hull_groans(seconds, seed=3, every=.9):
    """Thân tàu lớn rên: bản lề gỗ khô chạy thật chậm, tiếng này gối tiếng kia, không tiếng nào đều đặn. Đều một chút là nghe ra máy nổ."""
    names = ("sfx100v2_door_01", "sfx100v2_door_05", "wood_misc_04")
    rng = np.random.default_rng(seed)
    parts, when = [], 0.0
    while when < seconds - .3:
        groan = hit(THINGS + names[int(rng.integers(3))], float(rng.uniform(-20, -13)))
        groan = groan.fade(.15 * groan.seconds, .5 * groan.seconds).pan(float(rng.uniform(-.6, .6)))
        parts.append(peak(groan, float(rng.uniform(-12, -3))).after(when))
        when += every * float(rng.uniform(.5, 1.4))
    return layers(*parts).cut(0, seconds)


def splinter(tones, seed):
    """Gỗ gãy: mười hai vết nứt dồn trong chừng nửa giây, thưa dần. Một tiếng "rắc" đơn lẻ chỉ nghe như bẻ que."""
    names = ("wood_breaking_01", "attack_04", "bfh1_wood_breaking_03", "wood_falling_01", "wood_breaking_02", "bfh1_wood_breaking_01", "wood_cracking_03")
    rng = np.random.default_rng(seed)
    times = np.sort(rng.exponential(.12, 12))
    times[0], parts = 0, []
    for t in times:
        crack = hit(THINGS + names[int(rng.integers(len(names)))], float(rng.uniform(*tones)))
        parts.append(peak(crack, -4 - 14 * min(1, t / .48) + float(rng.uniform(-6, 0))).after(float(t)).pan(float(rng.uniform(-.7, .7))))
    return layers(*parts).lowpass(5000, 1)


@lru_cache(maxsize=None)
def stake_burst():
    """Cọc xuyên đáy tàu: gỗ vỡ sát tai, cả thân tàu dội, vỡ thêm một nhịp nữa rồi rên lên."""
    thump = layers(peak(hit(THINGS + "Big Thump", -5), -7), peak(hit(THINGS + "Beefy Thud 1", -3), -9), great_drum(0).pitch(-5).gain(-4), peak(hit(THINGS + "cannon_01", -9), -10))
    return peak(layers(thump.lowpass(400, 1), peak(splinter((-6, 0), 4), -2), peak(splinter((-8, -2), 21), -10).after(.5), creak(2.4, 1).gain(-10).after(.6)).drive(.18), -1)


@lru_cache(maxsize=None)
def plunge(seconds=4.0):
    """Nước ùa qua lỗ thủng."""
    fall = load("places/nature/waterfall.mp3", 6, seconds)
    return peak(fall.fade(.05, .5 * seconds), -7) + scatter([peak(hit(WATER + f"splash_{k:02d}", -7), -9) for k in (2, 5, 13, 14)],
                                                            np.linspace(.05, .6 * seconds, 7), np.random.default_rng(4), .5)


# ---------------------------------------------------------------- lửa
def fire(start, seconds, above=24):
    """Đuốc và đống lửa: tiếng củi nổ nằm trên một nền phừng thật trầm (nền còn tiếng xì thì nghe ra chảo rán). Bản thu có những tiếng nổ
    to gấp chục lần phần còn lại, nên ép chúng xuống, không để tiếng nào vọt khỏi nền quá chừng ấy dB."""
    pops = load("places/nature/campfire.mp3", start, seconds)
    blocks = (pops.samples[:len(pops.samples) // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)
    top = np.sqrt(np.median(blocks)) * 10 ** (above / 20)
    pops = pops._new(top * np.tanh(pops.samples / top)).highpass(300)
    flame = load("ambience/fireplace", 0, 20).lowpass(400, 1)
    return (flame if flame.seconds >= seconds else flame.loop(seconds, 2)).cut(0, seconds).at_loudness(-30) + pops.at_loudness(-34)


# ---------------------------------------------------------------- cung tên, gươm, giáp
@lru_cache(maxsize=None)
def bow(take=0):
    """Dây cung bật: dây đàn tranh trầm bị chặn ngay, thêm cánh cung gỗ."""
    return peak(peak(tranh("A2", True).pitch(-3 + take % 3).cut(0, .16).fade(0, .13), -9) + peak(hit(THINGS + "bfh1_wood_hit_02", 3), -13), -10)


SWISH = THINGS + "Micro Pack - Organic Wooshes/"
ARROWS = (("Gentle Swish", 0), ("Swish 6", -1), ("Gentle Swish", -4), ("Classic Swish 3", -4), ("Gentle Swish", -2))  # (bản thu, nửa cung); các bản còn lại nghe ra tiếng gà


@lru_cache(maxsize=None)
def arrow(take=0, seconds=.55):
    """Một mũi tên bay qua. Người nghe đứng yên, nên tiếng vút lên rồi hạ giọng khi đã qua."""
    name, tone = ARROWS[take % len(ARROWS)]
    swish = load(SWISH + name).highpass(350)
    loud = float(np.argmax(np.convolve((swish.samples ** 2).mean(1), np.ones(960) / 960, "same"))) / SR
    return peak(glide(swish.cut(max(0, loud - .4 * seconds)), tone + 1.5, tone - 1.5, seconds).fade(.4 * seconds, .5 * seconds), -10)


@lru_cache(maxsize=None)
def arrow_strike(take=0):
    """Tên cắm vào ván hoặc rơi xuống nước."""
    if take % 3 == 2:
        return peak(hit(WATER + "splash_14", 2 + take % 4), -14)
    return peak(hit(THINGS + ("bfh1_wood_hit_03", "wood_hit_08")[take % 3], 1 + take % 4), -12)


@lru_cache(maxsize=None)
def blade():
    """Gươm chém xuống: hơi gió nặng, cuối đường gươm mới có chút tiếng thép."""
    return peak(peak(arrow(2, .6), -3) + peak(hit(THINGS + "blade_03", -13), -20).after(.3), -12)


@lru_cache(maxsize=None)
def iron_ring(note="C#5", seconds=.9):
    """Mũi sắt bịt gậy: sắt chạm sắt, ngân gọn. Thanh sắt ngân ở 1 : 2,76 : 5,4 lần âm gốc, nên nghe ra sắt; ngân đều như chuông thì thành chuông xe đạp."""
    clang = hit(THINGS + "100-CC0-wood-metal-SFX/metal_hit_01", midi(note) - midi("C#5"))
    bar = layers(*(peak(ring(clang, hertz(midi(note)) * times, seconds * long), level) for times, long, level in ((1, 1, -4), (2.76, .75, -6), (5.4, .45, -12))))
    return peak(peak(clang, -3) + peak(bar, -9), -10)


@lru_cache(maxsize=None)
def cloth(take=0, seconds=1.0):
    """Áo giáp, vải áo cử động."""
    return peak(load(THINGS + f"Course Fabric {1 + take % 5}").highpass(160).cut(0, seconds).fade(.1, .3), -16)


@lru_cache(maxsize=None)
def wingbeat(take=0):
    """Một nhịp cánh chim lớn vỗ xuống: vải nặng quạt gió, vào êm, không có tiếng đập."""
    flap = load(THINGS + f"Course Fabric {(3, 1)[take % 2]}").pitch(-8).lowpass(1500)
    loud = float(np.argmax(np.convolve((flap.samples ** 2).mean(1), np.ones(4800) / 4800, "same"))) / SR
    air = load(THINGS + "Scratchy Fabric 3").highpass(300).lowpass(3000)
    return peak(layers(peak(flap.cut(max(0, loud - .22), .62).fade(.24, .34), -8), peak(air.cut(.1, .6).fade(.22, .34), -15)), -8)


# ---------------------------------------------------------------- vật rơi xuống nước
@lru_cache(maxsize=None)
def drop_in_water():
    """Mũi sắt rơi tõm, nước khép lại rồi nhỏ giọt."""
    return peak(layers(peak(hit(WATER + "bubble_02", -5), -4), peak(hit(WATER + "splash_14", -2), -6), peak(hit(WATER + "splash_03", -3), -14).after(.28)), -9)


@lru_cache(maxsize=None)
def plank(take=0):
    """Ván vỡ trôi chạm nhau trên mặt nước."""
    return peak(hit(THINGS + ("wood_hit_09", "bfh1_wood_hit_02", "impactPlank_medium_000", "wood_hit_05")[take % 4], -7 + take % 3).lowpass(1500), -12)
