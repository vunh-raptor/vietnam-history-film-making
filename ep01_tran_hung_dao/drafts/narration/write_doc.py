import sys; sys.stdout.reconfigure(encoding="utf8"); from lines import C, dur
T = 0; rows = []; body = []; clock = lambda v: f"{int(v) // 60}:{int(v) % 60:02d}"
for title, stamp, pic, have, L, src in C:
    need = sum(dur(t) for _, t, _ in L) + .65 * (len(L) - 1) + .9; sec = have or need + 1.2
    b = [f"## {title}", "", f"*Khoảng {clock(T)} · Hình: {pic}.*" + (f" *Chữ mốc trên hình:* **{stamp.replace(' / ', ' · ')}**" if stamp else ""), ""]
    for k, t, v in L: b.append("- " + (t if k == "k" else f"“{t}”" if not t.startswith(("Ông đáp:", "Sử ta chép:")) else t.split(": ", 1)[0] + f": “{t.split(': ', 1)[1]}”"))
    if src: b += ["", f"*Nguồn: {src}.*"]
    body += b + [""]; T += sec
total = T + 14
head = f"""# Con nước Bạch Đằng: lời kể theo thứ tự thời gian

Bản này sửa đúng chỗ người nghe chê: **không biết mỗi cảnh, mỗi sự kiện từ đâu ra**. Mỗi đoạn giờ mở bằng năm, nơi, người, và lý do; kết bằng việc xảy ra tiếp theo. Phim dài khoảng {clock(total)} (bản cũ 5:44), {sum(len(L) for *_, L, _ in C)} câu. Mọi cảnh đã dựng đều giữ, chỉ xếp lại thứ tự.

| Năm | Chuyện gì | Vì sao có chuyện ấy (phần mới thêm) |
|---|---|---|
| 1251 | Trần Liễu trối lại cho con | Vợ ông từng bị đưa sang làm hoàng hậu của em mình, là nhà vua |
| 1258 | Giặc sang lần một | Mông Cổ vừa chiếm Vân Nam, đòi vua Trần quy phục |
| 1279 | Nhà Nguyên gửi chiếu dọa | Nước Tống mất, họ bắt vua ta sang chầu; vua ta không đi |
| 1284 | Duyệt binh, Sát Thát, Diên Hồng | Họ hỏi "mượn đường" đánh Chiêm Thành, đường ấy xuyên qua nước ta |
| 1285 | Giặc sang lần hai, hai vua phải trốn | Mùa hè ta thắng lại, nhưng tướng Ô Mã Nhi chạy thoát |
| 1287–1288 | Giặc sang lần ba, trận Bạch Đằng | Ô Mã Nhi quay lại, hết lương, phải rút ra biển qua sông này |
| 1288 | Tù binh ở lăng vua, ngựa đá lấm bùn | Trước đó giặc từng đào chính lăng ấy |
| 1294 | Nhà Nguyên bãi binh | Họ định đánh lần thứ tư thì vua Nguyên mất |
| 1300 | Lời dặn của Trần Hưng Đạo | Vua sợ ông mất rồi giặc lại sang, nên tới hỏi kế |

"""
tail = """## Chỗ sử hai bên chép khác nhau

- **1258:** sử ta chép quân Trần đánh tan giặc ở Đông Bộ Đầu. *Nguyên sử* chép họ ở lại chín ngày rồi rút vì trời nóng.
- **1288:** *Toàn thư* chép thủy quân giặc đi đón thuyền lương mà không gặp. *Nguyên sử* chép họ đang rút về. Phim kể theo ý chung: hết lương, tìm đường ra biển.
- **Chuyện hỏi hai gia nô:** *Toàn thư* chép lời nói, không ghi năm nào, nơi nào, chỉ nói "khi nước loạn, quyền trong tay ông". Vì thế phim đặt vào năm 1285.
- Các câu trích là bản dịch của dự án, riêng hai câu thơ là bản dịch Trần Trọng Kim.
"""
open("loi_ke_theo_thoi_gian.md", "w", encoding="utf8").write(head + "\n".join(body) + "\n" + tail); print(clock(total), len(head) + len("\n".join(body)))
