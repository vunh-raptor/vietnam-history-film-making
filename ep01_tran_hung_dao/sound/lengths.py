"""Đo độ dài từng câu người kể đã đọc → render/sound/lengths.json. Bảng dựng lấy số này để đặt phụ đề, bản đồ và tiếng cho khớp nhau.

    python lengths.py          đo mọi câu; còn thiếu câu nào thì báo và thoát với mã lỗi 1"""
import json
import re
import sys
import wave
from pathlib import Path

EPISODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EPISODE))
VOICE = EPISODE / "render" / "sound" / "voice"
LENGTHS = EPISODE / "render" / "sound" / "lengths.json"


def words(text):
    return re.findall(r"\w+", text.lower())


def measure(shots, folder=VOICE):
    """({câu: số giây}, [câu chưa có tiếng, hoặc tiếng đọc chữ cũ])"""
    from storyboard import spoken

    done_file = folder / "done.json"
    done = json.loads(done_file.read_text("utf8")) if done_file.exists() else {}
    seconds, missing = {}, []
    for key, line, _ in spoken(shots):
        file = folder / f"{key}.wav"
        if not file.exists() or key not in done or words(done[key][2]) != words(line.spoken):
            missing.append(key)
            continue
        with wave.open(str(file)) as f:
            seconds[line.spoken] = round(f.getnframes() / f.getframerate(), 3)
    return seconds, missing


def main():
    sys.stdout.reconfigure(encoding="utf8")
    import storyboard

    seconds, missing = measure(storyboard.SHOTS)
    if missing:
        sys.exit(f"Còn {len(missing)} câu chưa có tiếng ({', '.join(missing[:8])}{'…' if len(missing) > 8 else ''}). Chạy scripts/narrator.sh.")
    LENGTHS.write_text(json.dumps(seconds, ensure_ascii=False, indent=1), "utf8")
    import importlib

    importlib.reload(storyboard)  # đọc lại với độ dài thật
    print(f"đã đo {len(seconds)} câu, tổng {sum(seconds.values()):.0f} giây; phim dài {storyboard.timeline(storyboard.SHOTS)[1] / storyboard.FPS:.1f} giây")
    for text, late in storyboard.LATE:
        if late > .6:
            print(f"  lùi {late:.1f} giây vì câu trước đọc dài: {text}")


if __name__ == "__main__":
    main()
