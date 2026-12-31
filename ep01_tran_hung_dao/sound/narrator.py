"""Người kể: VoxCPM2 chạy trên card đồ họa của máy, không gửi chữ nào ra ngoài. Giọng do máy nghĩ ra theo lời tả, không bắt chước người thật nào;
cả loạt phim dùng chung một giọng, cất ở assets/narrator/voice2.wav.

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
VOICE = EPISODE.parent / "assets" / "narrator" / "voice2.wav"
LOOK = "一位五十岁左右的越南北方男性，河内口音，嗓音低沉浑厚、温暖有磁性，史诗历史纪录片旁白，豪迈庄重，语速缓慢"  # đàn ông miền Bắc chừng năm mươi, giọng Hà Nội, trầm dày, ấm, lời dẫn phim sử thi, hào sảng, trang trọng, chậm
AUDITION = "Người Sài Gòn gọi tên ông mỗi ngày, để chỉ đường. Ít ai hỏi ông đang chỉ cái gì. Khoan thư sức dân, làm kế sâu rễ bền gốc, đó là thượng sách giữ nước."
LOOK_TAKE = 10

# Câu đã nghe và chọn: (lượt đọc, câu chữ kèm chỗ ngắt hơi). Tra theo chữ, nên đổi thứ tự cảnh không mất lượt đã chọn. Phẩy là ngắt ngắn, ba chấm là ngắt dài.
# Câu chưa có ở đây thì đọc lượt 1; nghe lại rồi ghi thêm, vì có lượt máy nuốt chữ, có lượt nó tự thêm chữ vào chỗ ngắt.
READING = [
    (1, "Cuối năm một nghìn hai trăm tám mươi bảy, giặc Nguyên Mông kéo sang đánh nước ta lần thứ ba."),
    (2, "Quân bộ tràn qua ải phía Bắc. Quân thủy men theo bờ biển, rồi ngược sông đi vào."),
    (2, "Hai cánh quân gặp nhau ở Vạn Kiếp."),
    (2, "Đoàn thuyền chở lương thì đi sau cùng. Tướng ta là Trần Khánh Dư đón đánh ở Vân Đồn. Lương thực mất sạch."),
    (2, "Trong làng, dân đã giấu hết thóc."),
    (1, "Không còn gì ăn, giặc phải rút về. Cánh quân thủy, do tướng Ô Mã Nhi dẫn đầu, tìm đường ra biển."),
    (1, "Đường ấy đi qua sông Bạch Đằng. Và ông đã chờ sẵn ở đó."),
    (1, "Nước lớn thì cọc ngập kín. Nước rút, cọc lại nhô lên."),
    (1, "Kế của ông là thế này."),
    (1, "Giặc muốn ra biển thì phải xuôi theo dòng sông này."),
    (1, "Ông cho cắm cọc, chắn ngang các cửa sông."),
    (1, "Quân ta nấp kín trong rừng, hai bên bờ."),
    (5, "Đợi nước lớn, một toán thuyền nhỏ ra khiêu chiến, rồi giả thua, nhử giặc đuổi vào bãi cọc."),
    (2, "Nước vừa rút, thuyền giặc mắc cạn. Quân ta hai bên cùng đổ ra."),
    (2, "Khó nhất là chờ cho đúng lúc. Đánh sớm, nước còn cao, giặc chạy thoát. Đánh muộn, cọc nhô lên, giặc quay đầu."),
    (24, "Đầu năm một nghìn hai trăm tám mươi lăm, chúng tràn xuống nước ta. Kinh thành Thăng Long rơi vào tay giặc."),
    (12, "Thế giặc mạnh quá. Thượng hoàng, là cha của vua, hỏi thử Trần Hưng Đạo: hay là ta đầu hàng?"),
    (1, "Ông đáp: Xin chém đầu thần trước, rồi hãy hàng."),
    (1, "Hai cha con nhà vua phải trốn trên một chiếc thuyền nhỏ. Còn thuyền rồng của vua thì cho chạy hướng khác, để lừa giặc."),
    (1, "Đi theo bảo vệ là Trần Hưng Đạo. Quân cả nước ở trong tay ông."),
    (3, "Mà cha của ông từng thù nhà vua."),
    (13, "Ai cũng liếc cây gậy bịt sắt trong tay ông, sợ ông trả thù."),
    (1, "Ông hiểu. Từ đó, ông chỉ chống cây gậy không."),
]


def words(text):
    return "".join(c if c.isalnum() else " " for c in text.lower()).split()


def reading(line):
    """(lượt, câu chữ) để đọc câu này."""
    return next(((take, text) for take, text in READING if words(text) == words(line.spoken)), (1, line.spoken))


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
            seconds = read_line(reading(lines[key])[1], take, OUT / "try" / f"{key}_{take}.wav")
            print(f"{key} lượt {take}: {seconds:.2f} giây, chữ hiện {lines[key].length:.2f} giây")
        return
    done_file = OUT / "done.json"  # câu nào đã đọc bằng giọng nào, lượt nào, chữ gì
    done = json.loads(done_file.read_text("utf8")) if done_file.exists() else {}
    for key, line in lines.items():
        take, text = reading(line)
        if done.get(key) == [voice, take, text] and (OUT / f"{key}.wav").exists():
            continue
        seconds = read_line(text, take, OUT / f"{key}.wav")
        print(f"{key}: {seconds:.2f} giây, chữ hiện {line.length:.2f} giây{' → ĐỌC DÀI HƠN CHỮ HIỆN' if seconds > line.length + .1 else ''}")
        done[key] = [voice, take, text]
        done_file.write_text(json.dumps(done, ensure_ascii=False, indent=1), "utf8")
    print(f"đủ {len(lines)} câu trong {OUT.relative_to(EPISODE.parent).as_posix()}")


if __name__ == "__main__":
    main()
