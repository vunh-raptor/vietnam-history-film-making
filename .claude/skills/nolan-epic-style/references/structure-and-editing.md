# Cấu trúc và dựng

Đọc khi viết kịch bản, lập bảng dựng, cắt ghép, viết lời kể, hoặc khi phim xem như bài giảng, rời rạc, đều đều.

## Mục lục
1. Bắt đầu từ một lựa chọn và một câu hỏi
2. Các mạch thời gian
3. Cho biết gì, lúc nào
4. Bảng dựng
5. Phủ góc: mỗi cảnh ít nhất ba góc máy
6. Nhịp
7. Điểm cắt
8. Lời kể và chữ
9. Cao trào
10. Duyệt

## 1. Bắt đầu từ một lựa chọn và một câu hỏi

Mỗi tập kể **một lựa chọn** của một con người, không kể tiểu sử. Trước khi viết cảnh nào, điền ba dòng:

- *Người ấy phải chọn giữa* ___ *và* ___.
- *Câu hỏi đặt ra trong phút đầu, bằng hình:* ___ (người xem tự hỏi được, không cần lời đọc hộ).
- *Hình cuối trả lời câu hỏi đó mà không nói ra:* ___.

Hình cuối và hình đầu nên là cùng một thứ, đã đổi nghĩa.

## 2. Các mạch thời gian

Kể theo thứ tự năm tháng biến phim thành bài học. Thay vào đó chọn hai hoặc ba mạch, **mỗi mạch chạy một tốc độ**, và cho chúng gặp nhau ở cao trào.

- Mạch chính là quãng ngắn nhất và căng nhất: một con nước, một đêm, một chuyến xe.
- Mạch thứ hai là cả đời người: vài khoảnh khắc cách nhau nhiều năm, cùng chạm vào lựa chọn.
- Mạch hiện tại chỉ mở và đóng phim, trừ khi có cớ rất mạnh để chen vào giữa.
- Mỗi mạch có một **đồng hồ nhìn thấy được**, nhắc lại ít nhất ba lần: mực nước trên thân cọc, ngọn nến ngắn dần, bóng nắng trên tường. Đồng hồ thay cho chữ báo giờ.
- Lần đầu gặp mỗi mạch có một dòng chữ ngắn báo nơi chốn và độ dài của nó. Sau đó không nhắc lại: ánh sáng và chất liệu của từng mạch phải tự phân biệt.
- Hai mạch phải cùng nói một chuyện bằng hai vật khác nhau. Ví dụ tập 1: nước giấu cọc, ông giấu lời cha; nước rút thì cả hai cùng lộ.

## 3. Cho biết gì, lúc nào

- Người xem biết bằng nhân vật, không hơn. Nhân vật chờ thì người xem cũng chờ mà chưa biết chờ gì.
- **Gieo rồi mới gặt.** Vật quan trọng xuất hiện sớm như một chi tiết bình thường, trở lại lúc nó quyết định.
- Mỗi điều nói một lần, bằng một kênh. Hình đã cho thấy thì lời im.
- **Ký ức chớp về** 8–14 khung, giữa hành động, không báo trước, không giải thích. Chỉ chớp hình người xem đã thấy đủ lâu trước đó (từ 2 giây): phim ngắn mà chớp hình lạ thì chỉ gây rối.
- **Phải chỉ ra một nơi thì mở bản đồ từ trọn nước Việt Nam** (chủ phim yêu cầu). Bắc ở trên, thấy cả dáng chữ S, đứng gần như yên chừng ba giây cho người xem nhận ra, rồi hạ liền một mạch xuống nơi ấy.
  - Dáng nước đọc được trong nửa giây: mây rẽ ra, trong biên giới sáng và ấm hơn ngoài một chút, bóng núi thật. Tô phẳng một màu thì thành miếng dán.
  - Hai nhãn chính là đủ: nơi người xem đang ở (đầu phim) và nơi sắp tới, nối bằng một sợi sáng chạy trước máy dọc theo đất nước. Mắt đi theo sợi sáng, máy rơi theo mắt.
  - Bản đồ nước ta có Hoàng Sa, Trường Sa.
  - Đồ nghề: `<tập>/earth/country_map.py` (dáng nước), `mark()` trong `lib/shotlist.py` (nhãn bám theo điểm), thử đường máy bằng hình nét trước khi mở Blender.
- Khi phân vân giữa giải thích thêm và để trống, hãy để trống, rồi thử với một người chưa đọc kịch bản. Họ hiểu sai việc gì đang xảy ra thì sửa; họ chưa hiểu vì sao thì giữ.

## 4. Bảng dựng

Nằm ở `<tập>/storyboard.py`, là chỗ duy nhất quyết định thứ tự, độ dài, lời, chữ. Viết xong bảng này rồi mới dựng cảnh, vì nó cho biết cần góc máy nào và bao nhiêu khung.

```python
Shot("stake_driving-foot", first=20, frames=60, strand="tide",
     eyes="người đóng cọc",
     learns="cọc được vót nhọn, đóng ngược đầu, trong đêm",
     join="mũi gậy sắt chìm xuống → vồ gỗ giáng xuống: cùng hướng rơi",
     lines=[place(.6, "SÔNG BẠCH ĐẰNG, 1288")])
```

- `eyes`: nhìn theo ai. Để trống là cú máy chưa có lý do tồn tại.
- `learns`: người xem biết hoặc cảm thêm điều gì. Hai cú liền nhau có cùng câu trả lời thì bỏ một.
- `join`: vì sao từ cú trước lại sang cú này. "Tiếp theo là" không phải lý do.
- Cùng một nguồn khung được dùng nhiều lần với `first` khác nhau: đan xen A–B–A–B rẻ hơn dựng cảnh mới và thường hay hơn.

`scripts/check_edit.py <tập>/storyboard.py` in dải mạch thời gian và bắt lỗi nhịp, lời, chữ.

## 5. Phủ góc: mỗi cảnh ít nhất ba góc máy

Một cảnh chỉ có một góc máy trôi chậm là tranh minh họa có chuyển động. Mỗi nơi chốn cần tối thiểu:

1. **Vào cảnh**: sau lưng hoặc ngang vai một người, bối cảnh ở phía trước họ.
2. **Việc đang làm**: tay, chân, vật, ở khoảng cách một cánh tay.
3. **Người nhìn**: mặt hoặc nửa mặt, đang nhìn cái gì; cú sau cho thấy cái đó.

Cộng một cận cảnh vật sẽ gặt lại sau này. Dựng thêm góc trong cảnh đã có gần như không tốn gì so với dựng cảnh mới, nên phủ góc trước khi thêm cảnh.

## 6. Nhịp

| Đoạn | Độ dài một cú |
|---|---|
| Mở đầu trên phố hôm nay | **một cú máy liền 50–70 giây, không cắt** |
| Mạch lịch sử vừa mở ra | 4–6 giây |
| Đặt chuyện | 3–6 giây |
| Căng dần | 2–4 giây |
| Cao trào | 1–2,5 giây, xen ký ức 8–14 khung |
| Ngay sau cao trào | một cú 6–10 giây, yên |
| Kết | 5–10 giây |

- **Đoạn mở đầu của mọi tập là một cú bay liền mạch từ đầu tới tượng hay con đường mang tên nhân vật.** Chủ phim muốn vậy từ đầu; bản cắt thành năm cú cứng đã bị hỏi lại. Đổi nhịp bằng tốc độ, độ cao, sáng tối: sà nước, lách dây văng, trượt dọc gương, đổ xuống phố, lượn chậm quanh tượng. Từ đó về sau phim mới cắt.
- Trung bình toàn phim, không tính đoạn mở đầu, 3–4,5 giây. Phim 5 phút khoảng 75–100 cú.
- Rút ngắn dần đều từng chặng, không ngắn đột ngột. Đỉnh của nhịp là một cú dài đặt sau chuỗi cú ngắn.
- Không ở một mạch quá 45 giây, không bỏ một mạch quá 90 giây khi các mạch đang đan nhau.
- Thời gian trong cảnh được nén bằng cắt, không bằng tua nhanh. Con nước rút là ba cú cách nhau một mực nước, không phải một cú nước tụt vèo vèo.

## 7. Điểm cắt

Mặc định là cắt cứng, trừ đoạn mở đầu không có điểm cắt nào (mục 6). Mờ dần chỉ dùng để mở phim, đóng phim, hoặc sang một thời khác một lần.

Chọn một lý do cho mỗi điểm cắt:
- **Hướng**: vật rơi xuống → vật giáng xuống; tay chỉ → thứ được chỉ.
- **Hình**: ngọn nến → ngọn đuốc; mũi gậy → mũi cọc; mặt nước phẳng → tấm chăn.
- **Ánh nhìn**: người nhìn → thứ họ thấy → người nhìn, giờ đã khác.
- **Đứt ngang**: cắt giữa động tác hoặc giữa câu, sang mạch kia. Dùng khi hai mạch đang cùng căng.
- **Trái nghịch**: ồn → lặng, đêm → trắng. Mỗi tập vài lần thôi.
- **Tiếng đi trước hình** khi làm âm thanh: ghi sẵn vào `join` tiếng nào kéo sang trước.

Ghi chỗ mắt người xem đang nhìn ở khung cuối và chỗ có chủ thể ở khung đầu; hai điểm nên trùng nhau hoặc cố ý lệch hẳn.

Đừng để hai cú máy liên tiếp cùng kiểu: tiến chậm rồi lại tiến chậm là dấu hiệu của phim trình chiếu.

## 8. Lời kể và chữ

- Tối đa 10–12 câu cho 5–6 phút; tổng thời gian có lời dưới 30%. Có ít nhất một đoạn dài hơn 40 giây không lời.
- Lời không tả hình đang thấy. Lời đi trước hoặc đi sau hình một nhịp, nói điều hình không nói được.
- Câu ngắn, danh từ cụ thể, động từ mạnh. Không tính từ ca ngợi: để hình làm việc đó.
- Câu trích lấy từ chính sử, ghi nguồn trên hình, giữ dưới hai dòng. Không diễn lại lời trích bằng lời kể.
- Chữ báo nơi chốn chỉ ở lần đầu mỗi mạch; tối đa ba thứ: nơi, năm, độ dài. Năm to, chú thích nhỏ: phim nhảy thời gian mà người xem không kịp thấy năm là lạc.
- Mỗi dòng chữ đặt vào góc trống và phẳng của **chính khung hình ấy** (`place(..., spot=, dark=)`), không cố định một góc cho cả phim. Nền tối chữ sáng, nền sáng chữ sẫm; phải viền đen quanh chữ thì nghĩa là đặt sai chỗ. Thử chữ trên đủ khung đầu và khung cuối, vì máy đang đi.
- Tựa phim đặt vào khung có một khoảng trống thật, đúng chỗ nhân vật nhìn hoặc chỉ tới. Tập 1 để tựa ở đầu ngón tay bức tượng, ngay sau câu hỏi ông đang chỉ cái gì: tựa phim thành câu trả lời. Đừng đè tựa lên mây, lá, đám đông.
- **Tên người phải nằm ở tựa và ở cuối phim.** Lời kể ít và chỉ gọi "ông", nên bỏ sót là cả phim không chỗ nào nói đang kể về ai, mà series lại nói về tên đường. Tựa lớn nhất, tên người nhỏ hơn một bậc, tên series nhỏ nhất.
- Chữ trên hình đọc kịp: dưới 17 ký tự mỗi giây, dưới 42 ký tự mỗi dòng.
- Thông tin khảo cổ, tên bãi cọc, số liệu tranh cãi: đưa vào phần tư liệu cuối phim, không để giữa hành động.

## 9. Cao trào

1. Trước cao trào có một quãng chờ thật sự, gần như không có gì xảy ra.
2. Mọi mạch cùng tới điểm chọn: người ấy chọn trong lòng ở đúng lúc sự việc bên ngoài ngã ngũ.
3. Cú máy ngắn dần, máy gần người dần. Trong trận đánh, người xem chỉ thấy một góc; địa hình đã được cho thấy rõ từ trước khi nổ ra.
4. Ký ức chớp về hai đến bốn lần, mỗi lần một hình đã gieo.
5. Cắt sang cú dài, lặng. Đây là chỗ người xem hiểu.
6. Cú va lớn nhất phải thấy được từ phía người chịu nó: vào hẳn bên trong (khoang tàu, trong nhà, trong hầm), giữ yên vài khung cho người xem kịp thấy chỗ ấy bình thường, rồi mới vỡ. Một người, một nguồn sáng ngay sau chỗ vỡ. Từ ngoài nhìn vào thì chỉ thấy hai vật chạm nhau.

## 10. Duyệt

- Ráp bản câm từ ảnh tĩnh ngay khi có bảng dựng, xem hết một mạch, không dừng.
- Ráp lại lần nữa từ bản xem chuyển động (nhỏ, không nhòe). Xem từng khung quanh mỗi lúc có vật chạm vật: vồ chạm cọc, mũi tên ghim, thuyền đâm. Đó là chỗ ảnh tĩnh đẹp mà phim sai.
- Tắt chữ và lời rồi xem lại. Vẫn theo được ai đang làm gì thì hình đã đủ.
- Với từng cú: bỏ đi thì mất gì? Không mất gì thì bỏ.
- Xem với một người chưa biết chuyện. Ghi lúc họ rời mắt, không ghi điều họ khen.
