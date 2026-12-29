"""Sinh docs/02_script.md từ storyboard.py, chỗ duy nhất quyết định thứ tự cảnh, lời kể và chữ.

    python tools/write_script_doc.py"""
import os
import re
import sys

EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, EP)
import storyboard as board  # noqa: E402

STRANDS = dict(today="hôm nay", tide="con nước", life="một đời")
HEADER = """# Tập 1: Con nước Bạch Đằng

**Đường:** Trần Hưng Đạo (TP.HCM) · **Thời lượng:** {length} · **{shots} cú máy**

**Lựa chọn:** giữa lời cha trối (lấy ngôi vua) và nước. Trận Bạch Đằng ai cũng biết; ít người biết vị tướng ấy mang trong lòng một lời xúi ông cướp ngôi, đúng lúc nắm toàn bộ binh quyền.

**Câu hỏi trong phút đầu, bằng hình:** bức tượng đang chỉ cái gì? **Hình cuối trả lời:** mặt nước đang chảy.

**Ba mạch đan nhau.** *Hôm nay* mở và đóng phim. *Con nước*: một đêm và một ngày năm 1288, đồng hồ là mực nước trên thân cọc. *Một đời*: 1251 tới 1300, đồng hồ là ngọn nến. Triều che cọc cũng như ông che lời cha; nước rút thì cả hai cùng lộ.

Câu trong ngoặc kép dịch từ sử sách, nguồn ở `01_sources.md`. Phần nào có căn cứ, phần nào tưởng tượng: `04_bach_dang_artifacts.md`. Lối kể và cách quay: skill `nolan-epic-style`.

> File này do `tools/write_script_doc.py` sinh ra từ `storyboard.py`. Muốn sửa lời hay thứ tự cảnh thì sửa ở đó."""


def minutes(frames):
    s = frames / board.FPS
    return f"{int(s // 60)}:{int(s % 60):02d}"


def plain(text):
    return re.sub(r"\{[^}]*\}", "", text).replace("/", " ").replace("|", "·").strip()


def spoken_and_shown(shot):
    out = []
    for line in shot.lines:
        text = plain(line.shown)
        out.append((text if line.spoken else f"*{text}*") + (f" ({line.source})" if line.source else ""))
    return "<br>".join(out)


def main():
    times, total = board.timeline(board.SHOTS)
    start = {id(s): t for t, s in times}
    out = [HEADER.format(length=minutes(total), shots=len(times))]
    for name, part in board.SECTIONS:
        out += ["", f"## {name}", "", "| Từ | Dài | Nguồn hình | Mạch | Nhìn theo ai | Người xem biết thêm | Vì sao cắt sang | Lời đọc và chữ |", "|---|---|---|---|---|---|---|---|"]
        for s in part:
            kind = STRANDS[s.strand] + (" (chớp về)" if s.flash else "")
            out.append(f"| {minutes(start[id(s)])} | {s.seconds:.1f} s | `{s.source}` {s.first}–{s.last} | {kind} | {s.eyes} | {s.learns} | {s.join} | {spoken_and_shown(s)} |")
    out += ["", "Chữ *nghiêng* chỉ hiện trên hình, không đọc.", ""]
    with open(os.path.join(EP, "docs", "02_script.md"), "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(out))
    print(len(times), "cú máy,", minutes(total))


if __name__ == "__main__":
    main()
