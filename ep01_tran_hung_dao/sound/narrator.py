"""Người kể: VoxCPM2 chạy trên card đồ họa của máy, không gửi chữ nào ra ngoài. Giọng do máy nghĩ ra theo lời tả, không bắt chước người thật nào;
cả loạt phim dùng chung một giọng, cất ở assets/narrator/voice.wav.

    scripts/narrator.sh                     đọc những câu chưa có tiếng, hoặc vừa đổi → render/sound/voice/
    scripts/narrator.sh try <câu> [lượt]    đọc một câu nhiều lượt → render/sound/voice/try/; nghe rồi ghi lượt hay nhất vào READING

Đọc xong thì trộn vào phim bằng scripts/sound.sh."""
import json
import sys
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile
import torch
from huggingface_hub import snapshot_download
from voxcpm import VoxCPM

EPISODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EPISODE))
from storyboard import SHOTS, spoken  # noqa: E402

OUT = EPISODE / "render" / "sound" / "voice"

# Giọng mẫu. Tả bằng tiếng Trung thì ra giọng nam trầm; tả bằng tiếng Việt lại ra giọng nữ.
VOICE = EPISODE.parent / "assets" / "narrator" / "voice.wav"
LOOK = "一位六十岁的河内男性，嗓音低沉温暖，庄严自豪，讲述民族英雄的故事，语速缓慢，停顿有力"  # người Hà Nội sáu mươi tuổi, trầm ấm, trang nghiêm, tự hào, kể chuyện anh hùng dân tộc, chậm, ngắt hơi dứt khoát
AUDITION = "Người Sài Gòn gọi tên ông mỗi ngày, để chỉ đường. Ít ai hỏi ông đang chỉ cái gì. Khoan thư sức dân, làm kế sâu rễ bền gốc, đó là thượng sách giữ nước."
LOOK_TAKE = 10

# Từng câu: (lượt đọc đã chọn, câu chữ kèm chỗ ngắt hơi). Phẩy là ngắt ngắn, ba chấm là ngắt dài. Mỗi lượt ra một cách đọc khác nhau.
# Đổi lượt hay đổi chỗ ngắt thì phải nghe lại, vì có lượt máy nuốt chữ, có lượt nó tự thêm chữ vào chỗ ngắt.
READING = {
    "intro_0001_1": (2, "Người Sài Gòn gọi tên ông mỗi ngày... để chỉ đường."),
    "intro_0001_2": (6, "Ít ai hỏi... ông đang chỉ cái gì."),
    "father_room-son_back_0001_0": (3, "Cha ông là anh ruột nhà vua... và hận vua, cho tới lúc chết."),
    "father_son-father_0001_0": (2, "Con không vì cha lấy được thiên hạ... thì cha chết dưới đất, cũng không nhắm mắt."),
    "tide_rising-covered_0001_0": (2, "Ông để lời ấy trong lòng... nhưng không cho là phải."),
    "royal_boat-watch_0001_1": (2, "Lúc này, binh quyền cả nước... nằm trong tay ông."),
    "royal_boat-glance_0020_0": (5, "Ai cũng liếc nhìn, cây gậy bịt sắt."),
    "campfire-back_0001_0": (3, "Có lần, ông đem lời cha ra... hỏi hai người gia nô."),
    "campfire-servant_0060_0": (7, "Làm kế ấy, tuy được phú quý một thời, mà để lại tiếng xấu, ngàn năm."),
    "red_river-back_0001_0": (1, "Nước sông... vì thế đỏ hết."),
    "stone_horses-hooves_0001_0": (2, "Tù binh được dâng ở lăng... của chính vị vua, mà cha ông hận."),
    "stone_horses-rows_0001_0": (4, "Người ta thấy, chân ngựa đá trước lăng, đều lấm bùn."),
    "last_counsel-face_0070_0": (1, "Khoan thư sức dân... làm kế sâu rễ, bền gốc... đó là thượng sách giữ nước."),
    "last_counsel-candle_0001_0": (1, "Lời cha... ông giữ gần năm mươi năm."),
    "ending_0001_0": (4, "Và chưa một lần, làm theo."),
}


def words(text):
    return "".join(c if c.isalnum() else " " for c in text.lower()).split()


def reading(key, line):
    """(lượt, câu chữ) để đọc câu này."""
    take, text = READING.get(key, (1, line.spoken))
    if words(text) != words(line.spoken):
        print(f"{key}: storyboard.py đã đổi chữ mà READING thì chưa, nên đọc thẳng câu mới")
        return 1, line.spoken
    return take, text


@lru_cache
def model():
    return VoxCPM.from_pretrained(snapshot_download("openbmb/VoxCPM2"), load_denoiser=False, optimize=False, device="cuda")


def read(text, take, **voice):
    speaker = model()
    torch.manual_seed(take)
    return np.asarray(speaker.generate(text=text, cfg_value=2.0, inference_timesteps=16, **voice), "f4").ravel()


def save(file, sound):
    file.parent.mkdir(parents=True, exist_ok=True)
    soundfile.write(file, sound, model().tts_model.sample_rate, subtype="PCM_24")


def read_line(text, take, file):
    """Đọc một câu nối tiếp ngay sau giọng mẫu, nên câu nào cũng cùng một người. Trả về số giây."""
    sound, rate = read(text, take, prompt_wav_path=str(VOICE), prompt_text=AUDITION, reference_wav_path=str(VOICE)), model().tts_model.sample_rate
    loud = np.flatnonzero(np.abs(sound) > .012 * np.abs(sound).max())  # bỏ khoảng lặng hai đầu
    sound = sound[max(0, loud[0] - int(.03 * rate)):loud[-1] + int(.15 * rate)]
    save(file, sound)
    return len(sound) / rate


def main():
    sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
    if not VOICE.exists():
        save(VOICE, read(f"({LOOK}){AUDITION}", LOOK_TAKE))
    voice = zlib.crc32(VOICE.read_bytes())
    lines = {key: line for key, line, _ in spoken(SHOTS)}
    if sys.argv[1:2] == ["try"]:
        key, takes = sys.argv[2], int(sys.argv[3]) if sys.argv[3:] else 8
        for take in range(1, takes + 1):
            seconds = read_line(reading(key, lines[key])[1], take, OUT / "try" / f"{key}_{take}.wav")
            print(f"{key} lượt {take}: {seconds:.2f} giây, chữ hiện {lines[key].length:.2f} giây")
        return
    done_file = OUT / "done.json"  # câu nào đã đọc bằng giọng nào, lượt nào, chữ gì
    done = json.loads(done_file.read_text("utf8")) if done_file.exists() else {}
    for key, line in lines.items():
        take, text = reading(key, line)
        if done.get(key) == [voice, take, text] and (OUT / f"{key}.wav").exists():
            continue
        seconds = read_line(text, take, OUT / f"{key}.wav")
        print(f"{key}: {seconds:.2f} giây, chữ hiện {line.length:.2f} giây{' → ĐỌC DÀI HƠN CHỮ HIỆN' if seconds > line.length + .1 else ''}")
        done[key] = [voice, take, text]
        done_file.write_text(json.dumps(done, ensure_ascii=False, indent=1), "utf8")
    print(f"đủ {len(lines)} câu trong {OUT.relative_to(EPISODE.parent).as_posix()}")


if __name__ == "__main__":
    main()
