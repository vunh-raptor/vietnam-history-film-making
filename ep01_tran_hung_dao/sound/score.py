"""Bản phối tiếng tập 1. Mỗi hàm là một đoạn phim, đọc từ trên xuống là nghe theo thứ tự phim. Ý đồ và sử liệu: docs/05_sound.md.

    ../../scripts/sound.sh                      trộn cả phim ra render/sound/ (mix.wav, stems/, credits.txt, report.txt)
    ../../scripts/sound.sh climax aftermath     chỉ vài đoạn, ghi ra render/sound/parts/, để nghe thử cho nhanh

Phim này nghe như một tiếng trống đồng vọng qua mặt nước. Cả phim là ba hồi chín tiếng: hồi một lúc duyệt binh, hồi hai lúc con nước
quay đầu, hồi ba là trận đánh; rồi chín tiếng rời tới hết phim."""
import sys
from dataclasses import replace
from functools import lru_cache

import background
import moments as m
import numpy as np
from filmsound import layers, load
from filmsound.clip import hertz, midi
from filmsound.library import Source
from foley import (arrow, arrow_strike, blade, bow, cloth, creak, drop_in_water, exhale, fire, heave, hull_groans, inhale, iron_ring, mallet, many_oars, mud_step, oar, plank, plunge,
                   scatter, shout, stake_burst, wingbeat)
from mixer import Mixer
from period_instruments import bamboo, bronze_drum, cymbals, gong, great_drum, hit, peak, rim, ring, small_drum, tranh

OUT = m.EPISODE / "render" / "sound"
VOICE = OUT / "voice"  # lời kể, do narrator.py đọc
NARRATOR = Source("giọng người kể", "giọng do máy tạo ra, không phải người thật (mô hình VoxCPM2, Apache-2.0)", "", "https://github.com/OpenBMB/VoxCPM")
WIND, RIVER, STREAM, WAVES, LEAVES = "places/nature/wind.mp3", "places/nature/river.mp3", "ambience/stream", "places/nature/waves.mp3", "places/nature/walk-on-leaves.mp3"
CRICKETS, FLAME, UNDERWATER, WATERFALL = "places/animals/crickets.mp3", "ambience/fireplace", "places/places/underwater.mp3", "places/nature/waterfall.mp3"
MUSIC = dict(stem="music")
LEAD = .5  # tiếng cảnh sau vào trước hình chừng này giây


@lru_cache(maxsize=None)
def drum_in(place, wet, force=1.0, up=0):
    """up: nâng mấy nửa cung. Trống đồng ngân La Đô# Si Mi; nâng 3 nửa cung thành Đô Mi Rê Sol, hợp giọng Đô trưởng của nhạc nền."""
    return bronze_drum(force).pitch(up).room(place, wet)


@lru_cache(maxsize=None)
def far(kind, *args):
    """Một tiếng gõ nghe từ bên kia sông."""
    return kind(*args).heard("far")


@lru_cache(maxsize=None)
def field_drum(take, force):
    """Trống cái ngoài bãi sông rộng."""
    return great_drum(take, force).room("hall", .18)


@lru_cache(maxsize=4)
def hum(notes, seconds):
    """Nền trầm của phim: tiếng chiêng đánh khẽ, kéo dài tới khi không còn nghe ra nhát đánh. notes: "A1 E2"."""
    steady = [gong(note, .3).cut(2, 6).lowpass(3.2 * hertz(midi(note)), 3).stretch(2.0, .5, seed=k) for k, note in enumerate(notes.split())]
    return layers(*(peak(one.loop(seconds, 2.5, seed=k + 3), -6 - 3 * k) for k, one in enumerate(steady)))


def tune(film, name, notes, level, place="hall", wet=.38, through=None, **how):
    """Vài nốt đàn tranh: [(giây, nốt)], thêm "~" sau nốt là rung dây."""
    for when, note in notes:
        string = tranh(note.rstrip("~"), trembling=note.endswith("~"))
        film.strike(name, (string.heard(through) if through else string).room(place, wet), when, level, **MUSIC, **how)


@lru_cache(maxsize=None)
def tutti(k):
    """Ba trống cái cùng đánh một nhát, tay người nên lệch nhau chừng một phần trăm giây."""
    one, two, three = (great_drum((k + n) % 4, 1.0, .6) for n in range(3))
    return layers(one, two.after(.009).pan(-.5), three.after(.014).pan(.5)).room("hall", .1)


def war_drums(film, start, end):
    """Trống trận đánh theo phách của nhạc nền: nhịp 3-3-2 dồn dập, càng về cuối càng dày, trống con đổ hồi vào cuối mỗi ô. Không dày quá 5 nhát trống cái một giây: dày hơn thì nghe ra máy nổ."""
    eighths = film.song.between(start, end, .5)
    for k, when in enumerate(eighths):
        place = round(film.song.in_bar(when) * 2) % 8  # móc đơn thứ mấy trong ô
        done, accent, last = k / len(eighths), place in (0, 3, 6), place > 5
        if accent or done > .35 or place % 2 == 0:
            film.strike("trống trận", heavy(k % 4), when, WAR - 4 * (not accent) + 1.5 * done, **MUSIC)
        if last or done > .6:
            for q in range(2):
                film.strike("trống con đổ hồi", small_drum(k + q, 1.0).pan((.6, -.6)[q]), when + q * film.song.half / 2, -18 + 4 * done + 2 * (last and q), **MUSIC)
        if place == 0 and k >= 8:
            film.strike("não bạt đầu ô", cymbals().room("hall", .3), when, -17, **MUSIC)


def knocks(film):
    """Giây của từng tiếng mõ con nước. Có nhạc nền thì mõ gõ đúng phách: bốn phách một tiếng, rồi hai, rồi mỗi phách một tiếng khi giặc đuổi tới."""
    if not film.song:
        return m.tide_knocks()
    first, last = m.at("stake_driving-foot", m.MALLET[-1]), m.IMPACT
    ambush, chase_on = m.shot("dawn_ambush-boat", 1)[0], m.shot("decoy-look_back")[0]
    beats = film.song.between(first + .9, last - .2)
    kept = [t for k, t in zip(range(len(beats), 0, -1), beats) if k % (1 if t >= chase_on else 2 if t >= ambush else 4) == 0]  # k: còn mấy phách nữa thì cọc xuyên đáy
    return [first, *kept, last]


THICK = 1.5  # càng lớn tiếng trống càng dày
WAR = -10.5  # nhát mạnh của trống trận (đỉnh sóng, dBFS), chưa kể phần đánh to thêm trong trận


@lru_cache(maxsize=None)
def heavy(k):
    """Ba trống cái đánh hết tay, nén nhẹ phần đỉnh cho dày: nghe to hơn mà đỉnh sóng không cao thêm, nên nhạc không hụt đi sau mỗi nhát."""
    clip = peak(tutti(k), 0)
    return clip._new(np.tanh(THICK * clip.samples) / np.tanh(THICK))


def five_beats(film, start, gap, groups, level=-4.5):
    """Trống ngũ liên: mỗi lượt năm tiếng gấp, cách nhau gap giây, rồi hụt một nhịp. Đó là nhịp thúc quân trong câu ca dao "Tùng tùng trống đánh
    ngũ liên, bước chân xuống thuyền nước mắt như mưa". Trống con lấp vào nhịp hụt để kéo sang lượt sau. Dày hơn 5 nhát một giây thì nghe ra máy nổ."""
    for group in range(groups):
        first = start + 6 * gap * group
        for k in range(5):
            film.strike("trống ngũ liên", tutti(group + k), first + gap * k, level - 2.5 * (0 < k < 4), **MUSIC)
        for k in range(3):
            film.strike("trống con chen nhịp hụt", small_drum(k, 1.0).pan((.6, -.6)[k % 2]), first + gap * (4.5 + k / 2), level - 10 + k, **MUSIC)
        film.strike("chiêng giữ nhịp", gong(("F#2", "C#2")[group % 2], .7), first, level - 13, until=first + 6 * gap + .8, fall=.8, **MUSIC)


def roll(film, name, start, end, gaps, levels, drums, seed=1, wander=.03, pans=(-.45, .4, -.1, .15), **how):
    """Một hồi trống: thưa rồi nhặt dần, khẽ rồi mạnh dần. Tay người nên không nhát nào thật đều. Trả về giây của nhát cuối."""
    rng = np.random.default_rng(seed)
    when, k = start, 0
    while when < end:
        done = (when - start) / (end - start)
        gap = gaps[0] * (gaps[1] / gaps[0]) ** done
        level = levels[0] + (levels[1] - levels[0]) * done + float(rng.uniform(-1.6, .6)) - (1.5 if k % 2 else 0)
        drum = drums[k % len(drums)].cut(0, max(.5, 3 * gap))  # càng dồn thì tiếng càng phải gọn
        film.strike(name, drum.fade(0, .6 * drum.seconds).pan(pans[k % len(pans)]), when + float(rng.normal(0, wander * gap)) * (k > 0), level, **MUSIC, **how)
        when, k = when + gap, k + 1
    return when


# ================================================================ hôm nay
def opening(film):
    """0:00 – 1:07. Dẫn: mặt sông và hàng cây lúc máy còn đứng yên, rồi gió, to nhỏ theo đúng tốc độ máy quay. Trống đồng điểm tiếng đầu khi mặt trống
    hiện trọn trong kính, tiếng thứ hai ở tựa phim."""
    end, glass, title, called = m.shot("intro")[1], m.drum_in_glass(), m.line("intro", "CON NƯỚC"), m.line("intro", "Người Sài Gòn")
    bridge, turn, mirror, street = (m.LEGS[name] for name in ("bridge", "turn", "mirror", "street"))
    low, climb = m.low_run()
    speed = lambda k, floor: [(t, max(floor, k * float(np.log10(max(v, .5) / 23)))) for t, v in m.along(m.SPEED)]
    calm = load(WIND, 44, 13).highpass(90)  # hạ cao độ thì ra gió; để nguyên hay lọc lấy tiếng rít thì tai nghe ra nước chảy
    film.bed("gió", calm.pitch(-7), 0, end + .8, -28, 1.5, 1.2, volume=speed(24, -17))
    film.bed("gió ù bên tai", calm.reverse().pitch(-9), 0, end, -33, 1.5, 1, volume=speed(48, -30))
    gust = load(WIND, 55.5, 10)  # cơn gió lớn trong bản thu dồn tới giây thứ 4,5
    film.bed("gió dồn lúc nhấc khỏi cầu mà rẽ", gust, turn - 2, turn + 7.6, -29, 2, 3)
    film.bed("gió dồn lúc vọt lên khỏi con đường", gust, climb - 2.5, climb + 7.1, -25, 2, 3)

    film.bed("nước vỗ chân bờ", load(WAVES, 60, 30).lowpass(3000), 0, turn, -34, 1.5, 4, volume=[(0, 0), (bridge - 5, 0), (bridge + 2, -14), (turn, -24)])
    film.bed("gió qua hàng cây ven sông", calm.pitch(-12), 0, bridge + 2, -35, 1.5, 5, volume=[(0, -3), (3, 0), (bridge - 5, 0), (bridge + 2, -14)])

    wires = load(WIND, 44, 13).width(.6)
    singing = layers(*(peak(ring(wires, hz, .9).pan(p), -8 - 2 * k) for k, (hz, p) in enumerate(((110, 0), (164.8, -.5), (220, .5), (329.6, -.3)))))
    film.bed("dây cầu ngân", singing, bridge - 7, turn + 4, -28, 3, 3, volume=[(bridge - 7, -14), (bridge - 2, -3), (bridge + 2, 0), (turn - 2, 0), (turn + 1, -8), (turn + 4, -24)], **MUSIC)
    film.bed("nền chiêng", hum("A1 E2", 28), 4, glass - .9, -31, 6, 1.6, volume=[(4, -16), (bridge, -5), (turn, 0), (mirror, -4), (glass - .9, -20)], **MUSIC)

    film.strike("trống đồng trong gương", drum_in("church", .5, up=film.bronze).lowpass(2600), glass, -10, **MUSIC)
    tune(film, "đàn tranh: hò xự xang xê", [(glass + 2.3 + 1.5 * k, note) for k, note in enumerate(("E4", "F#4", "A4", "B4~"))], -17)

    dry = load(LEAVES).highpass(1100)
    film.bed("lá khô lướt trên mặt đường", dry, street + 1.5, end, -30, 2, 2, volume=[(street + 1.5, -24), (low, -5), (low + 1.7, 0), (climb - 1.3, 0), (climb + 1.7, -10), (climb + 5.7, -16), (climb + 11.7, -24), (end, -30)])
    tune(film, "đàn tranh: cống, xê", [(called + 4.2, "C#5"), (called + 6, "B4~")], -17)  # sau câu gọi tên ông

    film.bed("nền chiêng dâng lên tựa phim", hum("A1 E2 A2", 14), title - 7, title + 6.5, -27, 5, 5, volume=[(title - 7, -14), (title, 0), (title + 2, -3), (title + 6.5, -12)], **MUSIC)
    roll(film, "trống dồn khẽ lên tựa phim", title - 4.6, title - .12, (1.05, .16), (-34, -21), [far(great_drum, k, .9) for k in range(3)], seed=3)
    film.strike("trống đồng, tựa phim", drum_in("hall", .4, up=film.bronze), title, -4.5, **MUSIC)
    film.strike("chiêng dưới tiếng trống", gong("A1", .6), title, -13, **MUSIC)


def orbit(film):
    """1:20 – 1:32. Dẫn: gần như không có gì, rồi tiếng rơi. Nhát vồ từ dưới bãi vọng lên trước khi thấy hình."""
    start, end = m.shot("earth", 1)
    first = m.at("stake_driving-mallet", m.MALLET[0])
    film.bed("gió của cú rơi", load(WIND, 56, 14).pitch(-6), end - 7.5, end, -24, 6.5, .015)
    film.bed("nước gần lại", load(RIVER, 20, 20).lowpass(1800), end - 4, end + .3, -34, 3.5, .3)
    for back, level in ((4, -30), (2, -23)):
        film.strike("nhát vồ xa vọng lên", far(mallet, 1, .2), first - back, level)


# ================================================================ đêm, nước cạn
def night(film):
    """1:32 – 2:02. Dẫn: nhát vồ trên đầu cọc. Hết đoạn này nó đã thành tiếng trống, và một chiếc mõ gỗ giữ lại nhịp ấy."""
    start, end = m.shot("stake_driving-mallet")[0], m.shot("general_waiting-face")[1]
    back, among, foot, bare = (m.shot(s)[0] for s in ("stake_driving-back", "stake_field-among", "stake_driving-foot", "tide_rising-bare"))
    general, hands, face = (m.shot("general_waiting-" + s)[0] for s in ("back", "hands", "face"))
    film.bed("đuốc cháy", fire(84, 34), start, end + .2, -35, .03, 1.2, volume=[(start, 0), (among, -4), (bare, -8), (general, -7), (hands, -3), (face, -2), (end, -5)])
    film.bed("dế", load(CRICKETS, 20, 60), start, end + .3, -47, .5, 1.5)
    film.bed("nước ròng vỗ xa", load(WAVES, 30, 40).lowpass(1800), start, end, -41, .5, 1.5, volume=[(start, -4), (bare, 0), (face, 5), (end, 5)])

    rng = np.random.default_rng(1288)
    for crew in range(6):  # những kíp khác trong bãi, lần lượt ngừng tay khi nước sắp lên
        when, stop = start + .35 + .31 * crew, bare + 2.3 * crew
        while when < stop:
            film.strike("những kíp đóng cọc khác", far(mallet, crew, .1 + .15 * crew).pan((-.8, .7, -.4, .5, -.95, .9)[crew]), when, -25 - 1.8 * crew, volume=None)
            when += 2 + float(rng.normal(0, .05))
    hits = [m.at("stake_driving-mallet", 30), m.at("stake_driving-back", 78), m.at("stake_driving-back", 126), m.at("stake_driving-foot", 78), m.at("stake_driving-foot", 126)]
    for k, (when, level, drum) in enumerate(zip(hits, (-5, -10, -10, -7, -5), (.15, .3, .4, .5, .65))):
        film.strike("nhát vồ", mallet(k, drum).room("valley", .22), when, level)
        film.strike("tiếng người vung vồ", heave(k), when - .3, -20)
    steps = [mud_step(k) for k in range(5)]
    walk = np.arange(among + .25, foot - .1, .62)
    film.add("chân đi trong bùn", peak(scatter(steps, walk - among, rng, .25, (-5, 0)), -19), among)
    film.add("người lội bùn", peak(scatter(steps, np.sort(rng.uniform(0, 11, 34)), rng, .9, (-12, -2)), -30), start + .4)

    film.bed("nền chiêng của đêm", hum("F#1 C#2 F#2", 15), general - 1.5, end + .8, -31, 3, 2.5, volume=[(general - 1.5, -10), (general + 2, 0), (face, -2), (end, -10)], **MUSIC)
    for k in range(5):  # nhát vồ đã thành trống
        far_beat = hits[-1] + 4 + 2 * k
        film.strike("trống xa", far(great_drum, k, .9), film.song.nearest(far_beat) if film.song else far_beat, -21 - 2.2 * k, **MUSIC)
    tune(film, "đàn tranh, hơi Nam", [(general + 1.0, "F#3"), (general + 2.8, "A3"), (general + 4.6, "B3~"), (face + .9, "C#4"), (face + 2.7, "B3~")], -19)
    film.strike("vải áo, chuôi gươm", cloth(1, 1.2), hands + .3, -27)
    film.strike("hơi thở của ông", exhale(1.5), face + 1.9, -30)


# ================================================================ 1251, rồi nước lên
def deathbed(film):
    """2:02 – 2:25. Dẫn: hơi thở của người cha. Không nhạc. Khi ông nói xong điều ông đòi, mọi tiếng tắt hẳn trên mặt người con."""
    start, end = m.shot("father_room-candle")[0], m.shot("father_son-son")[1]
    hands, asks, son = m.shot("father_hands-hands", 1)[0], m.shot("father_son-father")[0], m.shot("father_son-son")[0]
    film.bed("ngọn nến", load(FLAME, 2, 18).highpass(1400), start - LEAD, end, -47, .6, .5, volume=[(start, 0), (asks, 0), (asks + 1, -5), (son, -5)])
    film.bed("đêm ngoài tường", load(CRICKETS, 60, 40).heard("wall"), start - .2, end, -50, 1, .5)
    for breath_in, level in ((start + 1.2, -21), (start + 5.0, -23), (hands - .1, -19), (hands + 2.9, -22), (asks + 1.9, -28), (asks + 4.3, -30)):
        film.strike("người cha hít vào", inhale(.8).room("room", .25), breath_in, level - 5)
        film.strike("người cha thở ra", exhale(1.5).room("room", .25), breath_in + .95, level)
    film.strike("bàn tay siết", cloth(3, .7), hands + .5, -31)


def covered(film):
    """2:25 – 2:38. Dẫn: nước. Hơi thở cuối cùng, rồi nước khép lại; bốn nốt đàn tranh nghe từ dưới mặt nước, như lời ông giữ trong lòng."""
    half, hands, over = m.shot("tide_rising-half")[0], m.shot("father_hands-hands", 108), m.shot("tide_rising-covered")
    film.bed("nước lên quanh thân cọc", load(STREAM, 60, 30), half - LEAD, over[1] + .5, -31, 1.2, 1.5,
             volume=[(half - LEAD, -4), (hands[0] - .05, 0), (hands[0] + .05, -16), (hands[1] - .5, -16), (over[0] + .4, -3), (over[0] + 3, -8), (over[1], -8)])
    film.bed("sóng vỗ nhẹ", load(WAVES, 20, 30).lowpass(2200), half, over[1] + .6, -38, 1, 1.5, volume=[(half, 2), (hands[0], -14), (hands[1], -10), (over[0] + 1, 2), (over[1], 2)])
    film.strike("hơi thở cuối cùng", exhale(2.2).room("room", .25), hands[0] + .25, -19)
    film.bed("dưới mặt nước", load(UNDERWATER, 4, 30).lowpass(700), over[0] + .8, over[1] + .3, -39, 2, 1.5)
    tune(film, "đàn tranh dưới nước", [(over[0] + 2.0 + 1.15 * k, note) for k, note in enumerate(("E4", "F#4", "A4", "B4"))], -17, wet=.5, through="water")


# ================================================================ chờ, và những lần người ta nhìn ông
def hiding(film):
    """2:38 – 2:47. Dẫn: sự nín lặng. Nước vỗ mạn thuyền, gỗ cọt kẹt, vài hơi thở."""
    start, end = m.shot("dawn_ambush-boat", 1)[0], m.shot("dawn_ambush")[1]
    film.bed("nước vỗ mạn thuyền", load(WAVES, 45, 30).lowpass(2600), start - LEAD, end, -35, .8, .25)
    film.bed("ếch xa", load("places/animals/frog.mp3", 5, 30).lowpass(2600), start, end, -50, 1.5, .5)
    for k, (when, level) in enumerate(((.8, -24), (3.4, -28), (5.9, -25), (8.0, -29))):
        film.strike("thuyền cọt kẹt", creak(1.3, k), start + when, level)
    film.strike("người nấp thở", exhale(1.2), start + 2.2, -31)
    film.strike("người nấp thở", exhale(1.4), start + 6.9, -33)


def parade(film):
    """2:47 – 2:59. HỒI MỘT. Dẫn: trống trận. Ba tiếng cắc gọi, rồi một hồi trống dồn tới lúc gươm giơ hết tầm; quân thét "Sát! Thát!"."""
    start, end = m.shot("parade-ranks")[0], m.shot("tattooed_ranks-row")[1]
    raised = m.at("parade-general", m.SWORD_UP[1])
    film.bed("gió bãi duyệt", load(WIND, 44, 13), start, end + .3, -40, .05, .8)
    rng = np.random.default_rng(1284)
    film.add("áo giáp, cờ", peak(scatter([cloth(k, .9) for k in range(5)], np.sort(rng.uniform(0, 10.5, 20)), rng, .95, (-10, 0)), -28), start + .1)
    for k in range(3):
        film.strike("cắc, cắc, cắc", rim(k).room("hall", .25), start - .51 + .17 * k, -13 + k, **MUSIC)
    film.strike("tiếng trống đầu", layers(field_drum(0, 1.0).pan(-.4), field_drum(1, 1.0).pan(.4)), start, -6, **MUSIC)
    film.strike("chiêng mở đầu", gong("E2", .8), start, -12, until=raised, fall=1, **MUSIC)
    roll(film, "hồi trống duyệt binh", start + .8, raised, (.8, .085), (-10, -8), [field_drum(k, f) for k, f in ((0, 1.0), (1, .9), (2, 1.0), (3, .8))], seed=11)
    roll(film, "trống con chen vào", start + 3.1, raised, (.24, .075), (-20, -13), [small_drum(k, .9) for k in range(4)], seed=12, pans=(.6, -.6, .3, -.3))
    film.strike("nhát chốt", layers(field_drum(0, 1.0), field_drum(1, 1.0).pan(-.5), field_drum(2, 1.0).pan(.5)), raised, -5.5, **MUSIC)
    film.strike("chiêng chốt", gong("A1", .9), raised, -11, until=end + 1.5, fall=1.8, **MUSIC)
    film.strike("não bạt chốt", cymbals().room("hall", .3), raised, -17, **MUSIC)
    words = [("tattooed_ranks-tattoo", m.SHOUTS[0]), ("tattooed_ranks-row", m.SHOUTS[1])]
    for near, (shot, frame) in enumerate(words):
        for second in (False, True):
            when = m.at(shot, frame + m.SECOND_WORD * second)
            film.strike("Sát! Thát!", shout(second, (60, 110)[near], 12 + 7 * near).room("valley", .25), when - .05, -15 + 2 * near)
            film.strike("giậm chân, trống", layers(field_drum(second, 1.0), peak(hit("things/stomp", -2), -9)), when, -7 + 2 * near, **MUSIC)


def fleet(film):
    """2:59 – 3:06. Dẫn: biển. Tiếng thét tan vào nó. Rồi trở lại thuyền nấp, lặng như chưa có gì."""
    start, end = m.shot("fleet_at_sea-low")
    wait = m.shot("dawn_ambush-boat", 121)
    film.bed("biển", load(WAVES, 60, 30), start - .7, end, -25, 1.2, .06)
    film.bed("gió biển", load(WIND, 40, 14).pitch(-3), start - .3, end, -31, 1, .06)
    film.bed("hàng trăm thân tàu", hull_groans(8, 5, .5).room("hall", .3), start - .2, end, -30, 1.8, .06)
    film.bed("nền chiêng dưới đoàn tàu", hum("F#1 C#2", 8), start - .2, end, -27, 1.8, .06, **MUSIC)
    rng = np.random.default_rng(1287)
    film.add("buồm phần phật", peak(scatter([cloth(k, 1.4).pitch(-7) for k in range(5)], np.sort(rng.uniform(0, 4, 12)), rng, .9, (-8, 0)), -23).cut(0, end - start - .1).fade(0, .1), start + .1)
    film.bed("nước vỗ mạn thuyền", load(WAVES, 45, 10).lowpass(2400), wait[0], wait[1] + .3, -38, .02, .5)
    film.strike("thuyền cọt kẹt", creak(1.5, 1), wait[0] + 1.1, -28)


def royal_boat(film):
    """3:06 – 3:24. Dẫn: đàn tranh bỏ lửng hai nốt. Rồi mũi sắt: tuốt ra, ném đi, rơi tõm, chìm. Tiếng sắt nhỏ dần thành tiếng chiêng dưới đáy sông."""
    start, glance = m.shot("royal_boat-watch")[0], m.shot("royal_boat-glance")[0]
    pull, free, let_go = (m.at("iron_tip-hands", f) for f in m.IRON_TIP)
    sink, stakes = m.shot("under_hull-sinking_tip"), m.shot("under_hull", 1)
    film.bed("nước sương sớm", load(WAVES, 5, 25).lowpass(1800), start - LEAD, sink[0], -39, 1, .05)
    for when, level in ((start + 1.3, -27), (start + 4.4, -29)):
        film.strike("mái chèo chậm", oar(1, .4), when, level)
    tune(film, "đàn tranh bỏ lửng", [(start + .4, "B3"), (start + 5.1, "C#4~")], -20)  # một nốt trước câu kể, một nốt sau
    film.bed("nền chiêng căng dần", hum("F#1 C#2", 12), glance - .5, pull + 2, -33, 3, 2, **MUSIC)
    film.strike("mũi sắt bắt sáng", iron_ring("C#5", 1.6).room("hall", .4), glance + .9, -31)
    film.strike("tuốt mũi sắt", hit("things/Big Knife - Scrape 1", -5).cut(0, free - pull).fade(.08, .1), pull, -20)
    film.strike("mũi sắt rời gậy", iron_ring("B4").room("room", .3), free, -17)
    film.strike("ném xuống nước", drop_in_water().room("valley", .05), let_go + .45, -9)
    film.strike("thở ra nhẹ nhõm", exhale(1.5), let_go + 1.0, -27)
    tune(film, "đàn tranh, một nốt", [(let_go + 1.7, "E4")], -20)
    film.bed("dưới nước", load(UNDERWATER, 8, 30), sink[0], stakes[1], -29, .02, .02)
    film.bed("bọt nước", load("places/things/bubbles.mp3", 3, 6).lowpass(1800), sink[0], sink[1], -36, .05, 1)
    film.strike("tiếng sắt chìm", iron_ring("E4", 2.4).heard("water").room("hall", .5), sink[0] + .1, -20)
    film.strike("chiêng dưới đáy", gong("F#2", .6).heard("water"), stakes[0], -17, until=stakes[1], fall=.03, **MUSIC)
    film.bed("nền chiêng dưới đáy", hum("F#1 C#2 F#2", 6), sink[0] + 1, stakes[1], -27, 2, .03, **MUSIC)


def chase(film):
    """3:27 – 3:42. Dẫn: mái chèo và nhịp mõ đã có trống đi kèm. Sương tan, một dây cung bật, rồi cả đoàn tàu đuổi theo và trùm kín máy."""
    fog, row, pursuit, under = m.shot("decoy-look_back"), m.shot("decoy-stern"), m.shot("pursuit-chase"), m.shot("under_hull-gliding")
    loosed = m.at("decoy-look_back", m.FIRST_ARROW)
    film.bed("nước trong sương", load(WAVES, 70, 20).lowpass(2500), fog[0], row[0] + .2, -39, .05, .3)
    film.strike("cánh cung căng", creak(1.6, 1), loosed - 2.5, -29)
    film.strike("cánh cung căng", creak(1.2, 0), loosed - 1.2, -31)
    film.bed("đoàn tàu hiện ra trong sương", hum("F#1 C#2 F#2", 13), loosed - 2.2, under[1], -21, 2.5, .05,
             volume=[(loosed - 2.2, -22), (loosed, -8), (row[0], -9), (pursuit[0], -3), (under[0], -1), (under[1], 2)], **MUSIC)
    film.bed("thân tàu lớn rên", hull_groans(9, 7, .6).room("hall", .25), loosed - .5, under[0], -30, 1.5, .1, volume=[(loosed - .5, -8), (row[0], -10), (pursuit[0], 0), (under[0], 3)])
    film.strike("dây cung bật", bow(0), loosed, -9)
    film.land("mũi tên đi", arrow(1).pan(.2), loosed + .12, -19)
    rng = np.random.default_rng(26)
    for k in range(8):
        when = m.at("decoy-look_back", int(m.ENEMY_ARROWS[0] + (m.ENEMY_ARROWS[1] - m.ENEMY_ARROWS[0]) * k / 7)) + .22
        film.land("tên giặc bay qua", arrow(k, .4).pan(float(rng.uniform(-.9, .9))), when, -18 + float(rng.uniform(-6, 0)))
        film.strike("tên cắm", arrow_strike(k).pan(float(rng.uniform(-.8, .8))), when + .08, -19 + float(rng.uniform(-6, 0)))
    beat = m.OAR_CYCLE / m.FPS / 2
    for k, when in enumerate(np.arange(row[0] - .1, pursuit[0] + .8, beat)):
        for boat, pan in enumerate((0, -.6, .7)):
            film.strike("chèo gấp", oar(k + boat, 1 - .25 * boat).pan(pan), when + .09 * boat, (-13, -19, -21)[boat] - 6 * (when > pursuit[0]))
        if k % 2:
            film.strike("người chèo", heave(k), when + .05, -26)
    film.bed("nước xé trước mũi tàu", load(WATERFALL, 4, 20).pitch(-3).highpass(250), row[1] - .5, under[0] + .02, -25, .8, .02)
    film.bed("biển dưới đoàn tàu", load(WAVES, 60, 20), pursuit[0] - .3, under[0], -25, .6, .02)
    film.bed("dưới sống tàu", load(UNDERWATER, 10, 20), under[0], under[1], -26, .02, .05)
    film.bed("thân tàu lướt qua đầu", load(WATERFALL, 10, 12).pitch(-12).lowpass(420), under[0], under[1], -31, .05, .05, volume=[(under[0], -8), (under[1] - .4, 0), (under[1], 0)])
    for k, after in enumerate((.3, 1.4, 2.3)):
        film.strike("gỗ sống tàu kẹt", creak(1.6, k).heard("water"), under[0] + after, -15, until=under[1], fall=.03)


# ================================================================ câu hỏi bên lửa, nước quay đầu
def campfire(film):
    """3:42 – 3:53. Dẫn: đống lửa. Lửa cũng nín đi để nghe câu trả lời."""
    start, answer, turn = m.shot("campfire-back")[0], m.shot("campfire-servant")[0], m.shot("tide_rising-turning")[0]
    film.bed("đống lửa", fire(96, 14), start, turn + .1, -31, .05, .4, volume=[(start, 0), (answer, -2), (answer + 1.2, -8), (turn - 1, -8), (turn, -4)])
    film.bed("dế", load(CRICKETS, 90, 40), start, turn, -45, .3, .6)
    tune(film, "đàn tranh sau câu trả lời", [(turn - .3, "E4")], -22)


def turning(film):
    """3:53 – 4:05. HỒI HAI. Nước đứng rồi quay đầu. Mõ gọi trống, trống dồn lên; tới lúc thân tàu sà xuống thì chỉ còn tiếng mõ."""
    turn, eyes, tip, drop = m.shot("tide_rising-turning"), m.shot("campfire-general", 150), m.shot("tide_rising-breaking"), m.shot("under_hull", 107)
    flow = load(STREAM, 20, 12)
    film.bed("nước chảy ngược về", flow.reverse(), turn[0] - .4, turn[0] + 1.5, -27, .5, .6)
    film.bed("nước rút", flow, turn[0] + 1.2, eyes[0], -27, .8, .1)
    film.bed("lửa trong mắt ông", fire(114, 8), eyes[0], eyes[1], -37, .05, .05)
    film.bed("nước rút nhanh hơn", load(RIVER, 40, 20), eyes[1] - .3, drop[0], -28, .3, .03, volume=[(tip[0], 0), (tip[0] + 1.2, -12), (drop[0], -14)])
    film.bed("nền chiêng dâng lên", hum("F#1 C#2 F#2", 13), turn[0], drop[0], -23, 6, .03, volume=[(turn[0], -12), (eyes[0], -6), (tip[0], -6), (drop[0], -3)], **MUSIC)
    tune(film, "đàn tranh: ông đã chọn", [(eyes[0] + .5 + 1.05 * k, note) for k, note in enumerate(("E4", "F#4", "A4", "B4~"))], -17)
    for k, when in enumerate(t for t in knocks(film) if turn[0] <= t < drop[0]):  # mỗi tiếng mõ một nhát trống, mạnh dần
        done = (when - turn[0]) / (drop[0] - turn[0])
        inside = eyes[0] <= when < eyes[1]  # nghe từ trong lòng ông: đục hơn, xa hơn
        drum = far(great_drum, k % 4, .9) if inside else field_drum(k % 4, .5 + .5 * done)
        film.strike("trống dồn theo mõ", drum.pan((-.3, .3)[k % 2]), when, -22 + 17 * done - 3 * inside, **MUSIC)
    roll(film, "trống con dồn", tip[0], drop[0] - .05, (.26, .10), (-23, -14), [small_drum(k, .8) for k in range(4)], seed=22, pans=(.6, -.6, .3, -.3))
    film.strike("nước nhỏ từ đầu cọc", drop_in_water(), tip[0] + .7, -20)
    film.bed("dưới thân tàu", load(UNDERWATER, 20, 10).lowpass(500), drop[0], drop[1] + .15, -36, .02, .1)


# ================================================================ cao trào
def climax(film):
    """4:05 – 4:31. HỒI BA. Cọc xuyên đáy tàu: tiếng mõ tắt vĩnh viễn. Tiếng thân tàu cọ cọc ngân thành nốt trầm giữ suốt trận. Ống tre gọi nhau,
    rồi một hồi trống trận dồn tới mưa tên; ba lần ký ức chớp về là ba lần câm bặt. Sau cùng là im lặng."""
    hold, jolt = m.shot("ship_hold"), m.at("ship_strikes", m.JOLT)
    empty, arm, order, oars = m.shot("tide_rising-emptied")[0], m.shot("general_order-arm")[0], m.shot("general_order-back")[0], m.shot("ambush_closes-oars")
    bows, grip, still, quiet = m.shot("arrow_storm-archers"), m.shot("hull_on_stakes-gripped"), m.shot("general_order-still"), m.shot("battle_wide-quiet")[0]
    hand, iron, eyes = m.shot("father_hands-hands", 30), m.shot("iron_tip-hands", 104), m.shot("campfire-general", 200)
    storm = m.shot("arrow_storm")

    film.strike("cọc xuyên đáy tàu", stake_burst().room("room", .12), m.IMPACT, -3.5)
    film.add("nước ùa vào", peak(plunge(3), -12).cut(0, hold[1] - m.IMPACT - .3).fade(.25, .02), m.IMPACT + .3)
    film.strike("thân tàu khựng lại", layers(field_drum(0, 1.0).pitch(-5), peak(creak(2.2, 1), -9), peak(hit("things/cannon_01", -9).lowpass(600), -8)), jolt, -6)
    film.bed("thân tàu cọ cọc", hull_groans(14, 3, .7).room("hall", .2), jolt, quiet, -25, .1, .02, volume=[(jolt, 0), (empty, -2), (order, -8), (oars[0], -10), (still[0], -8), (quiet, -16)])
    film.bed("nốt trầm giữ suốt trận", hum("F#1 C#2 F#2", 14), jolt, quiet, -22, 1.5, .02, volume=[(jolt, 0), (order, -5), (oars[0], -7), (still[0], -5), (still[0] + .4, -9), (quiet, -11)], **MUSIC)
    film.bed("nước quanh tàu mắc cạn", load(WAVES, 60, 30), hold[1], quiet, -27, .02, .02, volume=[(hold[1], 0), (empty, -5), (order, -12), (oars[0], -30), (still[0], -30), (still[0] + 1, -20), (quiet, -20)])
    for k, (when, pan) in enumerate(((jolt + 1.15, .6), (jolt + 2.5, -.5), (jolt + 4.1, .8), (jolt + 5.9, -.8))):  # những chiếc sau không kịp dừng
        film.strike("tàu sau mắc cọc", stake_burst().heard("far").pan(pan), when, -15 - 2.5 * k)
    film.bed("nước rút khỏi bãi", load(STREAM, 40, 20), empty - .3, arm + .3, -28, .4, .5)

    film.land("gươm chém xuống", blade().room("hall", .3), m.at("general_order-arm", m.SWORD_DOWN[1]), -13)
    rng = np.random.default_rng(1300)
    catches = [m.at("ambush_closes-oars", m.OAR_CATCH), m.at("ambush_closes-blade", m.OAR_CATCH + m.OAR_CYCLE), m.at("ambush_closes", m.OAR_CATCH + 2 * m.OAR_CYCLE)]
    beat = (catches[1] - catches[0]) / 10  # hai lượt ngũ liên vừa khít giữa hai nhịp chèo: nhát thứ năm của lượt sau rơi đúng lúc mái chèo bổ xuống
    call = catches[0] - 12 * beat
    if film.song:  # có nhạc nền thì gọi theo móc đơn của nhạc
        beat = film.song.half
        call = film.song.nearest(catches[0]) - 12 * beat
    for boat, (after, pan, level, note) in enumerate(((0, -.2, -8, "A3"), (.52, .6, -12, "E3"), (.98, -.8, -14, "C#4"), (1.41, .9, -17, "A3"), (1.83, -.5, -19, "F#3"))):
        first = call + after  # ống tre gõ năm tiếng một, thuyền này gọi sang thuyền kia; trống nhận đúng nhịp ấy
        pace = beat * (1 + .02 * boat)
        for n, when in enumerate(first + pace * (6 * group + k) for group in range(2) for k in range(5)):
            if when < oars[0] - .04:
                film.strike("ống tre gọi quân", bamboo(boat, note).pitch(film.bronze).room("valley", .1 + .08 * boat).pan(pan), when, level - 1.5 * (n % 5 > 0), **MUSIC)

    film.strike("nhát trống lệnh", tutti(0), oars[0], -4, **MUSIC)
    if film.song:
        for k, when in enumerate(t for t in film.song.between(m.IMPACT + 1, oars[0]) if film.song.starts_bar(t)):
            film.strike("trống trận đầu ô", heavy(k % 4), when, -10 + .5 * k, **MUSIC)
        war_drums(film, oars[0], still[0])
    else:
        five_beats(film, catches[0], beat, 2)
        five_beats(film, catches[1] + 2 * beat, (hand[0] - catches[1] - 2 * beat) / 18, 3)  # lượt kế đáng lẽ vào đúng lúc ký ức chớp về: nhát trống ấy không bao giờ rơi
        five_beats(film, catches[2], (iron[0] - catches[2]) / 6, 1)
        roll(film, "hồi trống đổ trong mưa tên", storm[0], eyes[0], (.17, .11), (-7.5, -6), [tutti(k) for k in range(4)], seed=31, pans=(0,))
    for k, when in enumerate(catches):
        film.strike("mái chèo bổ xuống", oar(2 * k).room("hall", .15), when - .1, -13)
        film.strike("người chèo", heave(k), when - .05, -21)
    for pull in (catches[0], *np.arange(catches[1], storm[0], m.OAR_CYCLE / m.FPS)):  # chèo đều tay: cả trăm mái bổ xuống gần như một lượt
        film.strike("cả trăm mái chèo", many_oars(int(10 * pull)), pull - .2, -14)
    film.strike("quân ào lên", shout(False, 110, 30).room("valley", .4), oars[0] + .28, -12)
    film.strike("quân ào lên", shout(True, 110, 31).room("valley", .4), m.shot("ambush_closes")[0] + .1, -13)

    for k, when in enumerate(np.sort(rng.uniform(bows[0] + .1, bows[1], 12))):
        film.strike("dây cung bật", bow(k).pan(float(rng.uniform(-.8, .8))), when, -15 + float(rng.uniform(-6, 0)))
    volleys = [(bows[0] + .3, bows[1] + .4, 6, 4, -16), (grip[0], grip[1], 4, 6, -17), (storm[0], storm[1], 8, 20, -13)]
    for since, until, passing, landing, level in volleys:  # nhận ra mưa tên nhờ tiếng cắm vào gỗ; tiếng bay mà dày thì nghe ra chim vỗ cánh
        for k, when in enumerate(np.sort(rng.uniform(since, until, passing))):
            film.land("tên bay", arrow(k, .45).pan(float(rng.uniform(-.95, .95))), when, level + float(rng.uniform(-6, 0)))
        for k, when in enumerate(np.sort(rng.uniform(since, until, landing))):
            film.strike("tên cắm", arrow_strike(k).pan(float(rng.uniform(-.9, .9))), when, level + float(rng.uniform(-8, 0)))
    film.strike("ván tàu rên", creak(2.0, 0).pitch(-4).room("hall", .2), grip[0] + .1, -10)
    film.strike("não bạt", cymbals().room("hall", .3), storm[0], -13, **MUSIC)
    film.strike("chiêng vỡ ra", gong("F#1", .9), storm[0], -11, **MUSIC)

    film.strike("ký ức: hơi thở cha", inhale(.4), hand[0] + .02, -20, through=True)
    film.strike("ký ức: mũi sắt rời tay", iron_ring("B4").cut(0, iron[1] - iron[0]).fade(0, .1), iron[0] + .02, -18, through=True)
    film.bed("ký ức: lửa", fire(96, 4), eyes[0], eyes[1], -30, .01, .02, through=True)

    for k, (when, level) in enumerate(((.02, -8), (.62, -15), (1.35, -20), (2.15, -25))):  # trận đánh lùi xa khỏi ông
        film.strike("trống lùi xa", far(great_drum, k, 1.0), still[0] + when, level, **MUSIC)
    film.strike("hơi thở của ông", exhale(1.6), still[0] + .85, -23)


def aftermath(film):
    """4:31 – 4:46. Chín tiếng trống đồng bắt đầu. Trước đó là hai giây rưỡi không có gì, rồi thứ nhỏ nhất của phim: ván vỡ chạm nhau trên mặt nước."""
    quiet, red = m.shot("battle_wide-quiet"), m.shot("red_river-back")
    wake = quiet[0] + 2.5
    rng = np.random.default_rng(4)
    knocks = np.sort(rng.uniform(.05, red[1] - wake - .5, 13))
    knocks[0] = .05
    film.add("ván vỡ chạm nhau", peak(scatter([plank(k) for k in range(4)], knocks, rng, .8, (-9, 0)), -19), wake)
    film.bed("mặt nước sau trận", load(WAVES, 42, 20).lowpass(1800), wake + .3, red[1] + .3, -37, 2.5, .8)
    film.bed("gió nhẹ", load(WIND, 44, 13).lowpass(1200), wake + 1.5, red[1] + .5, -44, 3, 1)
    film.bed("quạ xa", load("places/animals/crows.mp3", 6, 14).heard("far"), wake + 3.2, red[1], -46, 1.5, 1)
    film.strike("tiếng một, bên kia sông", drum_in("church", .5, .3, up=film.bronze).heard("far"), quiet[0] + 5.4, -19, **MUSIC)
    film.strike("tiếng hai", drum_in("hall", .45, up=film.bronze), red[0], -10, **MUSIC)
    film.bed("nền chiêng", hum("F#1 C#2", 9), red[0], red[1] + 1.2, -33, 2, 2.5, **MUSIC)
    tune(film, "đàn tranh, hơi Nam", [(red[0] + 4.1, "C#4"), (red[0] + 5.0, "B3~")], -21)  # sau câu trích


def stone_horses(film):
    """4:46 – 4:56. Dẫn: gió trên lăng. Dưới chân ngựa đá có tiếng vó thật xa; thấy cả hàng ngựa đứng yên thì vó ngựa tắt."""
    start, rows, end = m.shot("stone_horses-hooves")[0], *m.shot("stone_horses-rows")
    film.strike("tiếng ba", drum_in("hall", .45, up=film.bronze), start, -9, **MUSIC)
    film.bed("gió trên lăng", load(WIND, 46, 11), start - .4, end + .3, -36, .8, 1, volume=[(start, -8), (rows - .5, -6), (rows + .8, 0)])
    film.bed("lá khô", load(LEAVES).highpass(1300), start, end, -46, 1, 1)
    stride, first = .46, start + 1.2
    for k, when in enumerate(first + stride * n + step for n in range(9) for step in (0, .12, .25)):
        if when < rows - .05:  # điệu "trống sắp" của trống tế xứ Nghệ dồn như vó ngựa xung trận: nghe ra ngựa mà vẫn là trống
            film.strike("trống sắp như vó ngựa", far(*((small_drum, k % 4, .5) if k % 3 else (great_drum, k % 4, .5))).pan(-.3 + .15 * (k % 5)), when, -27 + 13 * (when - first) / (rows - first) - 2 * (k % 3 > 0), until=rows, fall=.03, **MUSIC)


def last_counsel(film):
    """4:56 – 5:16. Dẫn: hơi thở, lần này là của chính ông. Hơi thở dứt trước, rồi nến tắt, rồi không còn gì."""
    start, words, hands, candle = (m.shot("last_counsel-" + s)[0] for s in ("king_back", "face", "hands", "candle"))
    gutter, out = (m.at("last_counsel-candle", f) for f in m.CANDLE)
    film.strike("tiếng bốn, ngoài sân", drum_in("hall", .4, .3, up=film.bronze).heard("wall"), start, -13, **MUSIC)
    film.bed("ngọn nến", load(FLAME, 4, 18).highpass(1400), start - LEAD, out, -46, .8, .02, volume=[(start, 0), (words + 1, -4), (candle, 2), (gutter, 4), (out, 6)])
    film.bed("đêm ngoài tường", load(CRICKETS, 40, 40).heard("wall"), start - .2, out, -50, 1, .6)
    for breath_in, level in ((start + 1.5, -23), (words - .4, -23), (words + 3.3, -26), (hands - .3, -24)):
        film.strike("ông hít vào", inhale(.9).room("room", .25), breath_in, level - 5)
        film.strike("ông thở ra", exhale(1.7).room("room", .25), breath_in + 1.05, level)
    film.strike("hơi cuối", exhale(2.4).room("room", .25), hands + 2.3, -22)
    for k, when in enumerate(np.linspace(gutter, out - .12, 5)):
        film.strike("lửa nến chới với", cloth(2, .22).highpass(700), when, -38 + 1.5 * k)
    film.strike("nến tắt", cloth(4, .16).lowpass(1200), out - .04, -30)


# ================================================================ trở về hôm nay
def ending(film):
    """5:16 – 5:44. Tiếng năm mở ra cả bầu trời. Đàn tranh đi xuống líu cống xê xang xự hò: câu hỏi đi lên từ đầu phim, giờ mới có câu trả lời.
    Nốt cuối, tiếng trống và con chim nằm giữa mặt trời cùng một lúc."""
    start, water, black = m.shot("ending", 1)[0], m.shot("ending", 145)[0], m.shot("black")[0]
    beats, close, sun = m.last_flight()
    title = m.line("black", "CON NƯỚC")
    film.strike("tiếng năm", drum_in("hall", .4, up=film.bronze), start, -5, **MUSIC)
    film.strike("chiêng", gong("A1", .6), start, -14, until=water, fall=2, **MUSIC)
    film.bed("gió trên cao", load(WIND, 44, 13), start, water + .5, -31, .03, .8, volume=[(start, -10), (start + 2.5, -6), (water - .5, 0)])
    wires = load(WIND, 44, 13).width(.6)
    singing = layers(*(peak(ring(wires, hz, .9).pan(p), -8 - 2 * k) for k, (hz, p) in enumerate(((110, 0), (164.8, .5), (220, -.5), (329.6, .3)))))
    film.bed("dây cầu ngân", singing, start, sun + 3, -32, 1.5, 3, volume=[(start, 0), (water, -4), (sun, -2), (sun + 3, -8)], **MUSIC)
    film.bed("nền chiêng", hum("A1 E2 A2", 15), start + .5, sun + .2, -30, 3, 2.5, **MUSIC)
    film.bed("nền chiêng về hò", hum("E2 B2", 12), sun - .6, m.LENGTH - 3, -30, 1.2, 6, volume=[(sun, 0), (black, -5), (m.LENGTH - 3, -14)], **MUSIC)

    film.bed("mặt sông", load(RIVER, 60, 40), water - LEAD, m.LENGTH - .3, -31, .8, 5, volume=[(water, 0), (black, -5), (m.LENGTH - 5, -9), (m.LENGTH, -12)])
    film.bed("nước sát máy", load(WAVES, 30, 30).highpass(300), water, black + 1, -34, .3, 3)
    pans = (-.7, .05, .12, .1, .05, 0)
    for k, when in enumerate(beats):  # chỉ ở đây mới nghe tiếng cánh: lần đầu con chim ra khỏi gương
        film.land("cánh chim vỗ", wingbeat(k).pan(pans[k % 6]), when, (-4, -8, -12, -16, -19, -22)[k % 6])
    film.land("chim lướt qua vai", arrow(2, .9).pitch(-12).lowpass(1500).pan(-.35), close, -20)

    step = 1.6
    answer = ("E5", "C#5", "B4", "A4", "F#4", "E4~")
    tune(film, "đàn tranh: líu cống xê xang xự hò", [(sun - step * (len(answer) - 1 - k), note) for k, note in enumerate(answer)], -9)
    tune(film, "đàn tranh, quãng tám dưới", [(sun - step * (len(answer) - 1 - k), note) for k, note in enumerate(("E4", "C#4", "B3", "A3", "F#3", "E3"))], -16)
    film.strike("tiếng sáu", drum_in("hall", .45, up=film.bronze), water, -12, **MUSIC)
    film.strike("tiếng bảy, chim giữa mặt trời", drum_in("hall", .45, up=film.bronze), sun, -7.5, **MUSIC)
    film.strike("chiêng", gong("E2", .6), sun, -14, **MUSIC)
    film.strike("tiếng tám, tựa phim", drum_in("church", .4, up=film.bronze), title, -8, **MUSIC)
    film.strike("tiếng chín", drum_in("church", .5, .3, up=film.bronze), title + 7.6, -11, **MUSIC)


# ================================================================ chiếc đồng hồ gỗ chạy suốt mạch con nước
def tide_clock(film):
    """Tiếng mõ của con nước: nghe được ở mọi cảnh của mạch ấy, mỗi nơi một kiểu, và nhặt dần cho tới lúc cọc xuyên đáy tàu."""
    ticks = knocks(film)
    span = lambda first, last: (m.shot(*first)[0], m.shot(*last)[1])
    places = [  # (từ, tới, độ mạnh, nghe qua cái gì)
        (*span(("tide_rising-bare",), ("general_waiting-face",)), -14, "open"),
        (*m.shot("tide_rising-half"), -12, "open"),
        (*m.shot("tide_rising-covered"), -19, "water"),
        (*span(("dawn_ambush-boat", 1), ("dawn_ambush",)), -16, "open"),
        (*m.shot("fleet_at_sea-low"), -13, "open"),
        (*m.shot("dawn_ambush-boat", 121), -15, "open"),
        (*m.shot("under_hull", 1), -15, "water"),
        (*span(("decoy-look_back",), ("pursuit-chase",)), -11, "open"),
        (*m.shot("under_hull-gliding"), -13, "water"),
        (m.shot("campfire-servant")[0] + 2.6, m.shot("campfire-servant")[1], -28, "open"),
        (*span(("tide_rising-turning",), ("tide_rising-breaking",)), -12, "open"),
        (m.shot("under_hull", 107)[0], m.IMPACT, -9, "hull"),
    ]
    sound = {"open": lambda k: bamboo(k).room("valley", .16), "water": lambda k: bamboo(k).drive(1.5).heard("water"), "hull": lambda k: peak(bamboo(k), -6) + peak(hit("things/bfh1_wood_hit_02", -3), -9)}
    made = {(place, k): make(k) for place, make in sound.items() for k in range(3)}
    drums = {k: field_drum(k, .5) for k in range(4)}
    chase_from, chase_to = m.shot("decoy-stern")[0], m.shot("pursuit-chase")[1]
    for n, when in enumerate(ticks[1:-1]):  # tiếng đầu là nhát vồ, tiếng cuối là cọc xuyên đáy: cả hai đã có trong cảnh
        for since, until, level, place in places:
            if since <= when < until:
                film.strike("mõ con nước", made[place, n % 3], when, level, **MUSIC)
        if chase_from <= when < chase_to:
            film.strike("trống theo mõ", drums[n % 4], when, -15.5 + 5 * (when - chase_from) / (chase_to - chase_from), **MUSIC)


# ================================================================ lời kể
def voices():
    """[(giây chữ hiện lên, câu, tiếng đọc)] của mọi câu phải đọc."""
    lines = m.spoken()
    if missing := [key for _, key, _ in lines if not (VOICE / f"{key}.wav").exists()]:
        sys.exit(f"Còn {len(missing)} câu chưa có tiếng đọc ({', '.join(missing)}). Chạy scripts/narrator.sh trước.")
    return [(shown, line, replace(load(VOICE / f"{key}.wav"), sources=frozenset({NARRATOR})).highpass(70).steady(.3)) for shown, key, line in lines]


def narration(film, lines):
    """Người kể và những câu trích sử, cùng một giọng. Đặt sau cùng, vì nền phải hạ xuống dưới lời. Tiếng nằm giữa khoảng chữ hiện trên hình."""
    for shown, line, voice in lines:
        when = shown + float(np.clip((line.length - voice.seconds) / 2, .1, .5))
        lowered = film.speak(line.spoken, voice, when, -24)
        print(f"  {when:7.2f}  đọc {voice.seconds:.2f} giây, chữ hiện {line.length:.2f} giây, nền hạ {abs(lowered):4.1f} dB: {line.spoken}")


SCENES = {  # tên đoạn: (hàm, cảnh đầu tiên của nó)
    "opening": (opening, "intro"), "orbit": (orbit, "earth", 1), "night": (night, "stake_driving-mallet"), "deathbed": (deathbed, "father_room-candle"), "covered": (covered, "tide_rising-half"),
    "hiding": (hiding, "dawn_ambush-boat", 1), "parade": (parade, "parade-ranks"), "fleet": (fleet, "fleet_at_sea-low"), "royal_boat": (royal_boat, "royal_boat-watch"), "chase": (chase, "decoy-look_back"),
    "campfire": (campfire, "campfire-back"), "turning": (turning, "tide_rising-turning"), "climax": (climax, "ship_hold"), "aftermath": (aftermath, "battle_wide-quiet"),
    "stone_horses": (stone_horses, "stone_horses-hooves"), "last_counsel": (last_counsel, "last_counsel-king_back"), "ending": (ending, "ending", 1),
}


def build(names=SCENES):
    lines = voices()
    film = Mixer(m.LENGTH, dict(sorted(((name, m.shot(*first)[0]) for name, (_, *first) in SCENES.items()), key=lambda each: each[1])))
    son, quiet, out = m.shot("father_son-son")[0], m.shot("battle_wide-quiet")[0], m.at("last_counsel-candle", m.CANDLE[1])
    film.silence(son, son + 2.4)  # ba lần im bặt: người con không trả lời; dòng sông sau trận; ngọn nến vừa tắt
    film.silence(quiet, quiet + 2.5)
    film.silence(out + .05, m.shot("ending", 1)[0])
    film.flashes = [m.shot("father_hands-hands", 30), m.shot("iron_tip-hands", 104), m.shot("campfire-general", 200)]
    if song := background.score(film):  # từ đây các đoạn bỏ nhạc cũ, giữ trống và tiếng động; trống gõ theo phách của nhạc
        film.song, film.bronze, film.harder = song, 3, 2.5
        film.fights = [(m.shot("parade-ranks")[0] - .6, m.shot("fleet_at_sea-low")[1]), (m.shot("decoy-look_back")[0], quiet)]
        film.talk = [(0, m.shot("intro")[1], 10, 1), *((a, b, 8.5, 2.5) for a, b in film.fights), *((*m.shot(f"map-{name}"), 8, 0) for name in ("war1258", "summer1285", "campaign"))]
    kept = [f for place in ("foley", "period_instruments", __name__) for f in vars(sys.modules[place]).values() if hasattr(f, "cache_clear")]
    for name, scene in [*((name, SCENES[name][0]) for name in names), ("tide_clock", tide_clock)]:
        scene(film)
        for f in kept:  # mỗi đoạn dùng tiếng riêng; quên tiếng của đoạn trước để không phình bộ nhớ
            f.cache_clear()
        print(f"  {name}", flush=True)
    narration(film, lines)
    return film


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if chosen := sys.argv[1:]:
        film = build(chosen)
        report = film.excerpt(min(film.spans[name][0] for name in chosen), max(film.spans[name][1] for name in chosen)).render(OUT / "parts")
    else:
        report = build().render(OUT, loudness=-17.2)
    print(report)
