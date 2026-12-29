# Những con đường mang tên người: kế hoạch series

Mỗi tập: một con đường ở TP.HCM → một con người → **một lựa chọn** trong đời họ. Dài 5–10 phút.

| Tập | Đường | Câu chuyện đề xuất | Nguồn gốc cần đọc |
|---|---|---|---|
| 1 | Trần Hưng Đạo | Lời cha trối và con nước Bạch Đằng (**đang dựng**) | Toàn thư, Nguyên sử |
| 2 | Võ Thị Sáu | Những ngày cuối ở Côn Đảo | Hồ sơ Bảo tàng Côn Đảo, nhân chứng |
| 3 | Nguyễn Huệ | Hành quân thần tốc Tết Kỷ Dậu 1789 | Hoàng Lê nhất thống chí, Đại Nam thực lục, Thanh thực lục |
| 4 | Hai Bà Trưng | Mùa xuân năm 40 | Hậu Hán thư, Toàn thư |
| 5 | Lê Lợi | Lê Lai và vòng vây Chí Linh | Lam Sơn thực lục, Toàn thư |
| 6 | Nguyễn Thị Minh Khai | Người phụ nữ ở khám Catinat | Hồ sơ Bảo tàng Phụ nữ Nam Bộ |

Tập 2–6 mới là đề xuất, **chưa kiểm chứng**. Tập có nhân vật cận đại nên xin ý kiến gia đình, bảo tàng.

## Quy trình một tập

Phong cách và cách tự kiểm nằm trong [nolan-epic-style](.claude/skills/nolan-epic-style/SKILL.md). Các bước:

1. **Sử liệu**: đọc nguồn gốc, lập bảng đối chiếu (mẫu: `ep01_tran_hung_dao/docs/01_sources.md`). Phần tưởng tượng ghi riêng.
2. **Ba dòng gốc**: người ấy phải chọn giữa gì và gì; câu hỏi ở phút đầu, đặt bằng hình; hình cuối trả lời.
3. **Bảng dựng** `storyboard.py`: hai đến ba mạch thời gian, mỗi cú máy nhìn theo một người. Nhờ người nghiên cứu sử duyệt lời kể.
4. **Cung đường thật**: mặt bằng từ OpenStreetMap, mặt tiền đo từ ảnh đường phố.
5. **Khung thử** từng góc máy, gom bảng ảnh theo cụm cảnh. Không dựng trọn cảnh, không dừng chờ duyệt từng cảnh.
6. **Bản câm** ghép từ khung thử để chỉnh nhịp.
7. **Dựng cuối một lần** khi cả phim đã ổn, rồi mới làm âm thanh.

Tập mới dùng lại `lib/` và chép khung thư mục của `ep01_tran_hung_dao/`: `storyboard.py`, `edit.py`, `docs/`, `scenes/`, `tools/`.
