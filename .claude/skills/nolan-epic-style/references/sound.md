# Âm thanh

Trang này nói phim của ta nghe ra sao. Bộ công cụ và cách làm từng tiếng nằm ở skill [film-sound](../../film-sound/SKILL.md), đọc cả hai trước khi làm.

Tập 1 có tiếng từ 30/12/2026: từng đoạn nghe gì, căn cứ nào, chỗ nào đã thử và hỏng ở [05_sound.md](../../../../ep01_tran_hung_dao/docs/05_sound.md). Bản tiếng trước đó, trong `ep01_tran_hung_dao/audio/`, đã bị bác: đừng lấy lại.

## Nguyên tắc

1. **Tiếng động trước, nhạc sau.** Dựng xong bản câm, đặt tiếng thật của nơi chốn: nước vỗ mạn, bùn hút chân, gỗ rên, dây căng, lửa. Phim phải xem được với chừng đó. Rồi mới hỏi chỗ nào cần nhạc.
2. **Nhạc mọc ra từ tiếng động.** Nhịp vồ đóng cọc thành nhịp trống; tiếng thân tàu cọ cọc thành nốt trầm kéo dài. Người xem không nhận ra lúc nào tiếng hết và nhạc bắt đầu.
3. **Nhạc cụ hợp thời.** Không dàn dây, không hợp xướng, không kèn đồng phương Tây. Nhà Trần có trống đồng, trống da, cồng, chiêng, phách, sáo trúc, nhị, đàn dây tơ. Được chồng thêm âm tổng hợp trầm, miễn không ai gọi tên được nó.
4. **Đồng hồ nghe được.** Mỗi mạch một nhịp nền. Mạch con nước là một nhịp gõ gỗ, nhanh dần thật chậm trong suốt phim và **dừng hẳn** khi con tàu mắc cọc.
5. **Im lặng là sự kiện.** Trước cú va, sau cao trào, và lúc ông nghe lời cha.
6. **Tiếng dẫn hình.** Tiếng cảnh sau vào trước hình 8–20 khung ở phần lớn điểm cắt.

## Từng mạch

| Mạch | Nền | Thứ riêng |
|---|---|---|
| Hôm nay | gió trên cao, lá, dây cầu ngân | tiếng vỗ cánh chỉ nghe khi chim ngang nắng |
| Con nước | nước, gỗ, hơi thở | nhịp vồ, sau thành trống |
| Ký ức | gần như lặng, một ngọn đèn cháy | tiếng thở của người cha; trở lại ở 1300 |

## Lời đọc

- Một giọng nam Bắc, trầm ấm, hào hùng (chủ phim yêu cầu, 31/12/2026; trước đó là lối kể thủ thỉ). Hào hùng nằm ở nhịp chậm, ngắt hơi dứt khoát và niềm tự hào, không nằm ở hét to.
- Cả loạt phim dùng chung một người kể, `assets/narrator/voice.wav`. Cách tạo và cách đọc ở `ep01_tran_hung_dao/sound/narrator.py`.
- Câu trích chính sử đọc chậm hơn lời kể một nhịp, trước và sau có khoảng lặng.
- Lời đặt sau cùng, khi nhạc và tiếng động đã yên chỗ. Nốt đàn nào rơi trúng giữa câu thì dời ra trước hoặc sau câu.
- Lời luôn nghe rõ. Phần này **không theo Nolan**: phim ông hay bị chê là nhạc lấn lời.

## Kỹ thuật

- Đo độ lớn tổng khoảng −16 LUFS cho web, đỉnh dưới −1 dBTP, nhưng giữ khoảng cách lớn giữa đoạn lặng và đoạn va đập.
- Dùng tiếng thu sẵn thì kiểm giấy phép và ghi vào phần tư liệu. Tải file mới về máy phải hỏi chủ phim trước.
