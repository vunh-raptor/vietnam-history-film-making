---
name: nolan-epic-style
description: Phong cách phim sử thi bắt buộc cho toàn bộ series "Những con đường mang tên người", rút từ cách Christopher Nolan làm The Odyssey (2026), Dunkirk, Oppenheimer và từ góp ý của chủ phim. Luôn dùng skill này trước khi viết kịch bản, lập bảng dựng (storyboard), viết lời kể, đặt máy quay, chỉnh ánh sáng, chấm màu, dựng hay sửa cảnh Blender, cắt ghép, làm nhạc và âm thanh cho bất kỳ tập nào, kể cả khi chỉ được bảo "sửa cảnh này", "làm tập 2", "cho điện ảnh hơn". Cũng dùng khi một cảnh bị chê phẳng, giả, đục, quá đỏ, mờ, chóng mặt, rời rạc, giống slide hoặc giống bài giảng. Epic historical film style guide - camera, light, colour, structure, editing, sound, with measuring scripts.
---

# Phim sử thi theo cách Nolan

Chủ phim đã bác bản tập 1 dựng theo lối minh họa: trời hồng tím, mây bông, mỗi cảnh một góc máy trôi chậm, lời kể giải thích từng hình. Skill này nói cách làm thay thế, vì sao, và cách tự kiểm trước khi đưa người xem.

Phim của ta ngắn, dựng bằng Blender, kể chuyện có thật. Ta lấy **cách nghĩ** của Nolan, không bắt chước bề mặt.

## Đọc phần nào, khi nào

| Đang làm | Đọc |
|---|---|
| Đặt máy, ánh sáng, màu, dựng hoặc sửa cảnh | `references/camera-and-light.md` |
| Kịch bản, bảng dựng, cắt ghép, lời kể, chữ | `references/structure-and-editing.md` |
| Nhạc, tiếng động, lời đọc | `references/sound.md`, rồi skill `film-sound` |
| Cần nguồn của một quy tắc, hoặc hai quy tắc đá nhau | `references/research.md` |

## Năm điều quyết định phong cách

1. **Mỗi cảnh thuộc về một người.** Máy quay đứng cạnh người đó, biết điều người đó biết. Cảnh không có người nào để đứng cạnh thì chưa quay được.
2. **Thật trước, đẹp sau.** Trời, bùn, gỗ, vải lấy từ ảnh thật; nắng theo giờ thật; máy ở chỗ một người có thể đứng. Người xem tha thứ cho thiếu chi tiết, không tha thứ cho thứ không thể có.
3. **Bối cảnh lo phần lớn lao, máy quay lo phần gần gũi.** Muốn hoành tráng thì để một người nhỏ, gần, trước một thứ khổng lồ. Bay lên cao cho thấy hết là cách làm yếu nhất.
4. **Thời gian là chất liệu.** Nhiều mạch, mỗi mạch một tốc độ, gặp nhau ở cao trào. Thứ tự năm tháng là của sách giáo khoa.
5. **Để người xem tự ráp.** Gieo sớm, gặt muộn, nói một lần. Hình đã nói thì lời im.

## Gu của chủ phim: đứng trên mọi quy tắc khác

- **Hình phải sắc nét.** Không theo kiểu nét mỏng của Nolan.
- **Tương phản mạnh, ngược nắng, có bóng đổ.** Nắng thuận sáng đều bị bác vì phẳng. Tượng và nhân vật lộ diện bằng dáng đen, viền nắng, rồi mới tới mặt.
- **Đoạn thành phố hôm nay**: vàng ấm, lá đỏ cam, cú sà sát mặt đường, vẫn thơ mộng. Không xe cộ, không người. Nhà cửa dựng đúng thật.
- **Không nhìn bằng mắt chim.** Chân trời thẳng, tiêu cự đứng yên, máy êm. Chim Lạc bay cùng máy, chỉ thấy qua bóng và phản chiếu, lộ diện trong tòa nhà gương; tới cú cuối phim mới ra khỏi gương.
- **Bản đồ mở từ trọn nước Việt Nam**, rồi mới hạ xuống nơi cần tới, để người xem hình dung được đó là vùng nào. Cách làm ở `structure-and-editing.md` mục 3.
- **Người Việt oai, có hồn, kiêu hãnh.** Màn xuất hiện phải có sức nặng.
- **Sử liệu đúng, nguồn rõ**, phần tưởng tượng ghi riêng trong tài liệu từng tập.
- Phim 5–10 phút, một câu chuyện, mở bằng cung đường thật.

## Quy trình một tập

1. **Hồ sơ sử liệu** (`docs/01_sources.md` của tập): nguyên văn, nguồn, mức chắc chắn, chỗ hư cấu.
2. **Ba dòng gốc**: chọn giữa gì và gì · câu hỏi ở phút đầu bằng hình · hình cuối. Chưa viết được ba dòng này thì chưa làm tiếp.
3. **Mạch và đồng hồ**: 2–3 mạch, mỗi mạch một tốc độ và một đồng hồ nhìn thấy được.
4. **Bảng dựng** trong `storyboard.py`: mọi cú máy có nhìn theo ai, biết thêm gì, vì sao cắt sang. Chạy `check_edit.py`, sửa tới khi sạch.
5. **Dựng cảnh theo bảng**: mỗi nơi ít nhất ba góc (vào cảnh, việc đang làm, người nhìn). Đo đường máy bằng `check_camera.py` trước khi dựng khung.
6. **Khung thử**: vài khung mỗi góc, đo bằng `check_look.py`, nhìn ở cỡ thật, gom bảng ảnh theo từng cụm cảnh. Không dừng chờ duyệt từng cảnh, không dựng trọn cảnh.
7. **Bản câm**: ghép từ ảnh tĩnh, rồi từ bản xem chuyển động cỡ nhỏ (`tools/preview_motion.py`). Xem một mạch, bỏ cú thừa, chỉnh nhịp. Dò chớp và giật bằng `tools/check_motion.py`: ảnh tĩnh đẹp không bảo đảm khung kế tiếp cũng đúng.
8. **Dựng cuối một lần** khi cả phim đã ổn. Âm thanh sau cùng, khi chủ phim bảo làm.

## Quy tắc nhanh

**Máy quay**
- Phần lịch sử: chỉ 26 mm và 41 mm. Muốn gần thì bước lại, 1–4 m.
- Ngang mắt, ngang vai, hoặc sát nước. Vào nơi mới bằng cách đi sau lưng nhân vật.
- Xoay ≤ 12°/giây, nghiêng ≤ 2°, tiêu cự cố định trong mỗi cú.
- Luôn có vật gần trôi qua khung.

**Ánh sáng và màu**
- Mặt trời sau hoặc chéo sau chủ thể, đất gần trong bóng, một vệt nắng ở chỗ quan trọng.
- Đêm chỉ có lửa; trong khung có một ngọn cháy trắng, phần còn lại được phép đen.
- Lịch sử: xám thép, nâu bùn, da và lửa ấm. Không hồng tím, không sao ban ngày. Đỏ để dành.

**Dựng**
- Cắt cứng. Mỗi điểm cắt có một lý do: hướng, hình, ánh nhìn, đứt ngang, trái nghịch.
- Trung bình 3–4,5 giây một cú; ngắn dần tới cao trào rồi một cú dài, lặng.
- Ký ức chớp 8–14 khung, chỉ chớp hình đã gieo.
- Tối đa 10–12 câu lời kể, dưới 30% thời lượng.

## Công cụ đo

Chạy từ gốc dự án, thêm `PYTHONIOENCODING=utf-8` nếu cửa sổ lệnh báo lỗi chữ Việt.

```bash
S=.claude/skills/nolan-epic-style/scripts
python $S/check_edit.py   ep01_tran_hung_dao/storyboard.py          # nhịp, mạch, lời, chữ
python $S/check_camera.py duong_may.json                            # nhòe, lia, nghiêng, sát vật
python $S/check_look.py   render/stills/x_*.jpg --mode gold         # nét, ám màu, đen; gold | day | mist | night
```

`camera_export.py` chạy trong Blender để ghi `duong_may.json`. Số đo để bắt lỗi, không để chấm điểm: qua hết các ngưỡng mà nhìn vẫn dở thì vẫn là dở.

## Bị chê thì tìm ở đâu

| Lời chê | Nguyên nhân thường gặp | Sửa |
|---|---|---|
| Chóng mặt, ảo | máy xoay nhanh, nghiêng, đổi tiêu cự | khóa hướng nhìn, chân trời thẳng, để tốc độ và độ cao tạo cảm giác |
| Mờ, nhòe | màn trập dài khi sà thấp, khoảng nét mỏng, dựng nhỏ phóng to | màn trập .18–.25, f/8, dựng 100% khi xem nét |
| Phẳng | nắng thuận, ánh phụ quá sáng, không vật gần | nắng ra sau, bớt ánh phụ, thêm lớp gần và sương |
| Quá đỏ, ngả nâu | tăng độ rực chung, phủ một màu | khớp theo dải sáng, bảng ở `camera-and-light.md` mục 5 |
| Giống tranh, giống game | trời vẽ, đồ sạch, máy bay lơ lửng, sáng đều | trời ảnh thật, bùn và nước, máy có chỗ đứng, bóng tối |
| Nhân vật như tượng | cho thấy cả người, sáng đều, đứng cân | tay, gáy, nửa mặt; lệch trọng tâm; nhìn vào một thứ cụ thể |
| Như bài giảng | theo năm tháng, lời giải thích hình | đan mạch, bỏ bớt lời, đưa tư liệu xuống cuối |
| Không biết đang ở đâu | bản đồ mở ngay vào vùng hẹp, mây che, không nhãn | mở từ trọn dáng nước, giữ yên ba giây, hai nhãn, một sợi sáng nối |
| Đều đều | cú nào cũng 8 giây tiến chậm | phủ góc, rút ngắn dần, đặt một cú dài sau chuỗi ngắn |
