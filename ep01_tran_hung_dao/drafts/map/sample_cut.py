"""Hình của hai đoạn mẫu: khung có sẵn của phim (chấm màu như bản cuối) + khung bản đồ, phụ đề đúng kiểu chữ của phim, tiếng do sample_mix.py trộn."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H); sys.dont_write_bytecode = True
import sample_plan as P
EP = os.path.expanduser("~/vietnam-history-film-making/ep01_tran_hung_dao").replace("\\", "/"); sys.path.insert(0, EP); import edit      # đổi thư mục làm việc về EP
sys.stdout.reconfigure(encoding="utf8"); OUT = f"{H}/sample"; W, HH = 1280, 536
STYLE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Segoe UI,28.0,&H00F2F2F2,&H000000FF,&H00101010,&H80000000,0,0,0,0,100,100,0.0,0,1,1.6,0,2,80,80,12,1
Style: Quote,Cambria,32.0,&H00D8E6F0,&H000000FF,&H00101010,&H80000000,0,1,0,0,100,100,0.0,0,1,1.6,0,2,80,80,9,1
Style: Loc,Segoe UI,30.7,&H00F2F2F2,&H000000FF,&H00101010,&H80000000,1,0,0,0,100,100,4.0,0,1,0.0,0,7,53,53,114,1
Style: Tag,Segoe UI,20,&H00909090,&H000000FF,&H00101010,&H80000000,0,0,0,0,100,100,0.5,0,1,0.0,0,7,53,53,32,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = lambda a, b, style, text, fade=150: f"Dialogue: 0,{edit.clock(a)},{edit.clock(b)},{style},,0,0,0,,{{\\fad({fade},{fade})}}{text}"
E = [ev(0, P.END("general_waiting-face"), "Tag", "Mẫu 1: kế đánh, nói tới đâu bản đồ chỉ tới đó", 300), ev(P.START["tattooed_ranks-row"], P.TOTAL, "Tag", "Mẫu 2: đoạn năm 1285 viết lại", 300)]
S = [list(q) for q in P.SUBS]
for i, (a, b, text, k) in enumerate(S):
    nxt = S[i + 1][0] if i + 1 < len(S) else 1e9; b = max(a + 1., min(b + .30, nxt - .084)); quote = k == "C4"
    E.append(ev(a - .02, b, "Quote" if quote else "Sub", "“Xin chém đầu thần trước, rồi hãy hàng.”\\N{\\fs17\\i0}Trần Hưng Đạo  ·  Đại Việt sử ký toàn thư" if quote else text.replace("/", "\\N")))
t = P.START["royal_boat-watch"]; E.append(ev(t + .4, t + 3.4, "Loc", "{\\an7\\1c&H18202C&}1285\\N{\\fs12}\\h\\N{\\fs23\\b0\\fsp1.3}hai vua lánh giặc", 300))
open(f"{OUT}/sample.ass", "w", encoding="utf-8-sig").write(STYLE + "\n".join(E) + "\n")


def frames():
    for source, first, n, _ in P.SHOTS:
        if source == "black":
            for _ in range(n): yield np.zeros((HH, W, 3), "u1")
        elif source.startswith("map/"):
            for i in range(n): yield cv2.imread(f"{H}/out/{source[4:]}/f_{i + 1:04d}.jpg")
        else:
            pick = list(range(first, first + n))
            with ThreadPoolExecutor(6) as pool: yield from pool.map(lambda k: edit.graded(f"{EP}/render/frames/{source}/f_{k:04d}.jpg", source, k, (W, HH)), pick)


mp4, sound = sys.argv[1], f"{OUT}/sound/mix.wav"; os.chdir(OUT); n = 0
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{HH}", "-r", "24", "-i", "-", "-i", sound, "-vf", "pad=1280:720:0:92:black,ass=sample.ass,format=yuv420p", "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", f"{P.TOTAL:.3f}", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
for im in frames(): ff.stdin.write(np.ascontiguousarray(im).tobytes()); n += 1
ff.stdin.close(); assert ff.wait() == 0; print(mp4, n, "khung", round(n / 24, 2), "giây", round(os.path.getsize(mp4) / 1e6, 1), "MB")
