"""Nhạc cụ hợp thời Trần, dựng từ bản thu thật trong các kho tự do (CC0). Cái nào là nhạc cụ thật, cái nào thế chỗ: docs/05_sound.md.

Cả phim chỉ có năm nốt, lấy từ chính cái trống đồng. L. M. Nickerson (1999) đo một trống đồng Karen, thấy các âm quanh 330, 277,
247 Hz và một tiếng ngân sâu quanh 55 Hz: E4, C#4, B3, A1. Thêm F# là đủ hò xự xang xê cống: E F# A B C#.
Tựa vào E thì nghe ra hơi Bắc (hôm nay, lúc duyệt binh); tựa vào F# thì cũng năm nốt ấy nghe ra hơi Nam (đêm, chiến trận)."""
from functools import lru_cache

import numpy as np
from filmsound import SR, Clip, layers, load
from filmsound.clip import db, midi
from scipy.signal import lfilter

BRONZE = {55.0: (-2, 4.4), 247.0: (-5, 3.6), 277.0: (-6, 3.2), 330.0: (-6, 2.8)}  # Hz: (độ mạnh dB, giây ngân tới lúc tắt 60 dB)
KEY = 3  # mọi nhạc cụ có cao độ nâng lên 3 nửa cung: năm nốt của phim thành Đô Rê Mi Sol La, cùng giọng với bản nhạc nền (background.py)
SPLIT = 1.0035  # mặt trống đúc tay không tròn đều nên mỗi âm tách làm đôi, sát nhau: nghe ra tiếng ngân dập dềnh


def peak(clip, decibels):
    """Chỉnh theo đỉnh sóng. Dùng cho tiếng gõ ngắn, nơi đo độ lớn trung bình không có nghĩa."""
    return clip.gain(decibels - db(float(np.abs(clip.samples).max())))


def ring(clip, hz, seconds):
    """Để một tiếng gõ thật ngân ở đúng một cao độ, như một thanh đồng có cao độ ấy bị nó đánh vào."""
    pole, turn = np.exp(-6.908 / (seconds * SR)), 2 * np.pi * hz / SR
    longer = np.pad(clip.samples, ((0, max(0, int(seconds * SR) - len(clip.samples))), (0, 0)))
    return clip._new(lfilter([1 - pole], [1, -2 * pole * np.cos(turn), pole * pole], longer.astype(float), axis=0))


@lru_cache(maxsize=None)
def hit(name, semitones=0.0):
    """Một bản thu tiếng gõ, bỏ khoảng trống phía trước để đặt đúng khung hình."""
    clip = load(name).pitch(semitones)
    level = np.abs(clip.samples).max(1)
    return clip.cut(max(0, int(np.argmax(level > level.max() * .05)) / SR - .002))


@lru_cache(maxsize=None)
def bronze_drum(force=1.0):
    """Trống đồng: một nhát vồ bọc da vào mặt trống. Thế chỗ: trống lớn và chiêng thật, cho ngân ở bốn âm đã đo được.

    force: 0 là đánh khẽ (mềm, ít tiếng kim), 1 là đánh hết tay."""
    skin = hit("orchestra/EthnicLargeMallet_hit_ff_1" if force > .5 else "orchestra/EthnicLargeMallet_hit_mf_1", -3.2)  # 66 Hz xuống 55 Hz
    metal = hit("orchestra/gong_hit_fff.wav" if force > .5 else "orchestra/gong_hit_mf.wav").cut(0, 5)
    struck = peak(skin, -6) + peak(metal, -12)
    sung = [peak(layers(ring(struck, hz, seconds).pan(-.35), ring(struck, hz * SPLIT, seconds).pan(.35)), level) for hz, (level, seconds) in BRONZE.items()]
    shimmer = peak(metal.highpass(600).lowpass(1500 + 4500 * force).fade(0, 4.2), -27 + 9 * force)
    knock = peak(hit("orchestra/slitdrum1_ff_1", -5), -24 + 6 * force)
    return peak(layers(*sung, peak(skin, -4), shimmer, knock).fade(0, 1), -3).pitch(KEY)


@lru_cache(maxsize=None)
def great_drum(take=0, force=1.0, ringing=2.2):
    """Trống cái mặt da: trống da trăn mặt rộng mấy thước, đứng hàng đầu dàn nhạc Đại Việt (Trần Phu, 1293). take: 0–3, để hai nhát liền nhau không giống hệt.

    ringing: tiếng vang bao lâu. Đánh dồn thì phải ngắn, không thì các nhát nhòe vào nhau, nghe như động cơ chứ không ra trống."""
    loud, soft = ("ff_1", "ff_2", "f_1", "ff_1"), ("mf_1", "f_1", "mf_1", "pp_1")
    skin = hit(f"orchestra/EthnicLargeMallet_hit_{(loud if force > .55 else soft)[take % 4]}", -2.4 + .25 * (take % 4))
    low = hit("orchestra/BDrumNewhit_v7_rr1" if force > .55 else "orchestra/BDrumNewhit_v5_rr1", -4).cut(0, 2.2).fade(0, 1.4)
    boom = ring(skin, 69, 1.5) + peak(ring(skin, 109, 1.0), -8)  # mặt da căng trên tang gỗ lớn: "tùng" chứ không phải "bịch"
    stick = peak(small_drum(take).pitch(-10.5).cut(0, .4).fade(0, .25), -3 - 10 * (1 - force))  # dùi chạm da: nhờ nó mà loa điện thoại cũng nghe ra trống
    edge = peak(rim(take), -11 - 10 * (1 - force))
    whole = layers(peak(skin, -3), peak(low, -9), peak(boom, -7), stick, edge).highpass(45)
    return peak(whole.cut(0, ringing).fade(0, .7 * ringing), -3 - 12 * (1 - force))


@lru_cache(maxsize=None)
def small_drum(take=0, force=1.0):
    """Trống con, tiếng cao và gắt hơn, đánh chen giữa các nhịp trống cái."""
    name = ("tenor_lower/tenor_fff_1", "tenor_lower/tenor_fff_2", "tenor_lower/tenor_ff_1", "tenor_lower/tenor_ff_2")[take % 4]
    return peak(hit(f"orchestra/{name}", 1.5 + .3 * (take % 3)), -6 - 12 * (1 - force))


@lru_cache(maxsize=None)
def rim(take=0):
    """Tiếng "cắc": dùi gõ vào tang trống."""
    return peak(peak(hit(f"orchestra/EthnicLargeStick_rimshot_{1 + take % 2}", -1).highpass(180), -8) + peak(hit("orchestra/slitdrum2_ff_1", 5), -10), -8)


@lru_cache(maxsize=None)
def gong(note="A2", force=.5):
    """Chiêng. Bản thu có âm chính 143 Hz; đổi tốc độ cho âm ấy rơi đúng nốt."""
    name = "orchestra/gongHit_f.wav" if force > .8 else "orchestra/gongHit_mf" if force > .4 else "orchestra/gongHit_p"
    shift = midi(note) + KEY - (69 + 12 * np.log2(142.6 / 440))
    return peak(hit(name, round(shift, 2)).lowpass(900 + 3500 * force, 1).cut(0, 16).fade(0, 9), -6)


@lru_cache(maxsize=None)
def cymbals(force=1.0):
    """Não bạt nhỏ."""
    return peak(hit("orchestra/crash_hit_ff_tight.wav" if force > .5 else "instruments/cymbal_crash1_short1", 2).highpass(300), -8)


@lru_cache(maxsize=None)
def bamboo(take=0, note="A2"):
    """Ống tre gõ gọi quân: "lấy ống tre lớn gõ gọi nhau, xa cũng nghe" (Trần Phu). Cũng là chiếc đồng hồ gỗ của con nước. Thế chỗ: mõ gỗ thật."""
    body = hit("orchestra/LogDrumLo_MedM_v3_rr1_Sum", midi(note) + KEY - (69 + 12 * np.log2(108.4 / 440)))
    edge = hit(f"orchestra/slitdrum{take % 3}_ff_1", -1)
    return peak(peak(body, -10) + peak(edge, -4), -6)


FILE_NOTE = {"A": "B", "B": "C#", "C#": "D#", "E": "F#", "F#": "G#"}  # cây đàn thu mẫu lên dây B C# D# F# G#: hạ một cung là đúng năm nốt của phim


@lru_cache(maxsize=None)
def tranh(note, loud=False, trembling=False):
    """Đàn tranh thật, mười sáu nốt từ A2 tới A5. trembling: tay trái rung dây."""
    name = note[:-1]
    file = f"{FILE_NOTE[name]}{int(note[-1]) - (name != 'B')}"  # tên tệp thấp hơn tiếng thật một quãng tám
    folder, tail = ("Vibrato", "_vib_ff_1" if loud else "_vib_mf_1") if trembling else ("Normal", "_ff_1" if loud else "_mf_1")
    flat = -.37 if file == "C#3" else 0  # dây này của cây đàn thu mẫu căng hơi già
    return peak(hit(f"instruments/Chordophones/Zithers/Dan Tranh/{folder}/{file}{tail}.wav", -2 + flat + KEY), -9)
