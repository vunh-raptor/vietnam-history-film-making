"""Đọc bảng dựng của một tập, in dải mạch thời gian và chỉ ra chỗ sai nhịp, lời quá dày, chữ đọc không kịp.

    python check_edit.py <tập>/storyboard.py [--minutes 5 10]

storyboard.py phải có SHOTS là danh sách Shot (lib/shotlist.py). Ngưỡng lấy từ references/structure-and-editing.md.
Số đo để bắt lỗi; hết lỗi rồi vẫn phải ráp bản câm từ ảnh tĩnh và xem một mạch."""
import argparse
import importlib.util
import os
import sys

HOLD, ABSENT = 45, 90  # giây: ở một mạch tối đa, bỏ một mạch tối đa
AVERAGE = (3.0, 4.6)  # giây một cú, không tính đoạn mở, đoạn kết và chớp ký ức
FLASH = (8, 14)  # khung
NARRATION_MAX, QUOTES_MAX, SPOKEN_SHARE, SILENCE = 12, 4, .30, 40
CHARS_PER_SECOND, CHARS_PER_LINE = 17, 42


def load(path):
    path = os.path.abspath(path)
    sys.path[:0] = [os.path.dirname(path), os.path.join(os.path.dirname(path), "..", "lib")]
    spec = importlib.util.spec_from_file_location("storyboard", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clean(text):
    """Bỏ mã định dạng {\\...} của phụ đề."""
    out, depth = [], 0
    for c in text:
        depth += c == "{"
        if not depth:
            out.append(c)
        depth -= c == "}"
    return "".join(out)


def strips(times, total, fps):
    """Mỗi mạch một dòng, mỗi ký tự hai giây."""
    names = list(dict.fromkeys(s.strand for _, s in times))
    n = int(total / fps / 2) + 1
    print("\nDải thời gian (mỗi ký tự 2 giây)")
    for name in names:
        row = [" "] * n
        for start, s in times:
            if s.strand == name:
                a, b = int(start / fps / 2), max(int((start + s.frames - 1) / fps / 2), int(start / fps / 2))
                for i in range(a, b + 1):
                    row[i] = "·" if s.flash and row[i] == " " else "█"
        print(f"  {name:6s}|{''.join(row)}|")
    print("  phút  |" + "".join(f"{i // 30:<30d}" for i in range(0, n, 30))[:n] + "|")


def check(times, total, fps, minutes):
    bad = []
    say = lambda start, text: bad.append(f"{int(start / fps // 60)}:{start / fps % 60:04.1f}  {text}")
    story = [(t, s) for t, s in times if s.strand != "today"]

    if not minutes[0] <= total / fps / 60 <= minutes[1]:
        say(total, f"cả phim dài {total / fps / 60:.1f} phút, cần {minutes[0]}–{minutes[1]}")
    opening = next((i for i, (_, s) in enumerate(times) if s.source != times[0][1].source), len(times))
    if opening > 1:
        say(0, f"đoạn mở đầu bị cắt thành {opening} cú, cần một cú máy liền")
    for i, (t, s) in enumerate(times):
        empty = [k for k in ("strand", "eyes", "learns", "join") if not getattr(s, k)]
        if empty:
            say(t, f"{s.source}: chưa điền {', '.join(empty)}")
        if i and s.learns and s.learns == times[i - 1][1].learns:
            say(t, f"{s.source}: người xem không biết thêm gì so với cú trước")

    # nhịp
    plain = [s.frames / fps for _, s in story if not s.flash]
    if plain and not AVERAGE[0] <= sum(plain) / len(plain) <= AVERAGE[1]:
        say(0, f"trung bình một cú {sum(plain) / len(plain):.1f} giây, cần {AVERAGE[0]}–{AVERAGE[1]}")
    late = [(i, t, s) for i, (t, s) in enumerate(times) if .5 * total < t < .95 * total and s.strand != "today"]
    if late:
        i, t, quiet = max(late, key=lambda x: x[2].frames)
        before = [s.frames / fps for _, s in times[max(0, i - 12):i] if not s.flash][-8:]
        print(f"\nCú lặng sau cao trào: {quiet.source} {quiet.frames / fps:.1f} giây; tám cú trước đó trung bình {sum(before) / len(before):.1f} giây")
        if sum(before) / len(before) > 2.5:
            say(t, "các cú trước cú lặng chưa đủ ngắn (cần dưới 2,5 giây)")
        if quiet.frames / fps < 6:
            say(t, "chưa có cú dài, lặng từ 6 giây sau cao trào")

    # mạch
    for name in dict.fromkeys(s.strand for _, s in story):
        mine = [(t, t + s.frames) for t, s in story if s.strand == name and not s.flash]
        for (_, a), (b, _) in zip(mine, mine[1:]):
            if (b - a) / fps > ABSENT:
                say(a, f"bỏ mạch {name} {(b - a) / fps:.0f} giây (tối đa {ABSENT})")
    run, name = None, None
    for t, s in [(t, s) for t, s in times if not s.flash] + [(total, None)]:
        if s is None or s.strand != name:
            if name and name != "today" and (t - run) / fps > HOLD:
                say(run, f"ở mạch {name} liền {(t - run) / fps:.0f} giây (tối đa {HOLD})")
            run, name = t, s and s.strand

    # ký ức
    for i, (t, s) in enumerate(times):
        if s.flash:
            seen = sum(q.frames for _, q in times[:i] if q.source == s.source and not q.flash) / fps
            if not FLASH[0] <= s.frames <= FLASH[1]:
                say(t, f"{s.source}: chớp {s.frames} khung, cần {FLASH[0]}–{FLASH[1]}")
            if seen < 2:
                say(t, f"{s.source}: chớp hình mới thấy {seen:.1f} giây, cần gieo từ 2 giây")

    # lời và chữ
    lines = sorted(((t / fps + q.at, q) for t, s in times for q in s.lines), key=lambda x: x[0])
    voiced = [(a, q) for a, q in lines if q.spoken]
    told, quoted = sum(q.style == "Sub" for _, q in voiced), sum(q.style == "Quote" for _, q in voiced)
    share = sum(q.length for _, q in voiced) / (total / fps)
    gaps = [(b - a, a) for a, b in zip([0] + [a + q.length for a, q in voiced], [a for a, _ in voiced] + [total / fps])]
    print(f"Lời: {told} câu kể, {quoted} câu trích, {share:.0%} thời lượng; quãng lặng dài nhất {max(gaps)[0]:.0f} giây")
    if told > NARRATION_MAX or quoted > QUOTES_MAX:
        say(0, f"{told} câu kể (tối đa {NARRATION_MAX}), {quoted} câu trích (tối đa {QUOTES_MAX})")
    if share > SPOKEN_SHARE:
        say(0, f"lời chiếm {share:.0%}, tối đa {SPOKEN_SHARE:.0%}")
    if max(gaps)[0] < SILENCE:
        say(0, f"không có quãng nào im lời đủ {SILENCE} giây")
    for (a, q), (b, r) in zip(voiced, voiced[1:]):
        if a + q.length > b:
            say(b * fps, f"lời đè lên câu trước {a + q.length - b:.1f} giây: “{clean(r.text)[:40]}”")
    for a, q in lines:
        if q.style not in ("Sub", "Quote", "Loc"):
            continue
        rows = clean(q.text).split("/") + [r for r in [getattr(q, "note", "")] if r]
        speed = sum(map(len, rows)) / max(q.length, .1)
        if speed > CHARS_PER_SECOND:
            say(a * fps, f"chữ đọc không kịp, {speed:.0f} ký tự/giây: “{rows[0][:40]}”")
        if max(map(len, rows)) > CHARS_PER_LINE + 6 * (q.style == "Quote"):
            say(a * fps, f"dòng chữ dài {max(map(len, rows))} ký tự: “{max(rows, key=len)[:46]}”")
        if len(rows) > 2:
            say(a * fps, f"chữ quá hai dòng: “{rows[0][:40]}”")
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("storyboard")
    a.add_argument("--minutes", nargs=2, type=float, default=(5, 10))
    a = a.parse_args()
    board = load(a.storyboard)
    times, total = board.timeline(board.SHOTS)
    print(f"{len(times)} cú máy, {total / board.FPS:.1f} giây ({total / board.FPS / 60:.1f} phút)")
    strips(times, total, board.FPS)
    problems = check(times, total, board.FPS, a.minutes)
    print("\n" + ("Không thấy lỗi nhịp, lời hay chữ." if not problems else f"{len(problems)} chỗ cần xem:"))
    for p in problems:
        print("  " + p)
    sys.exit(bool(problems))
