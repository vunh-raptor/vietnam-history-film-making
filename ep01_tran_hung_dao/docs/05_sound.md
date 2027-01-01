# Tập 1: âm thanh

**Phim này nghe như một tiếng trống đồng vọng qua mặt nước.**

Năm 1293 sứ nhà Nguyên Trần Phu (陳孚) sang Đại Việt, về nhà còn viết: 金戈影裏丹心苦，銅鼓聲中白髮生, *trong bóng giáo vàng lòng son khổ, giữa tiếng trống đồng tóc trắng mọc*. Tiếng trống làm sứ giặc bạc tóc là tiếng dẫn của cả phim. Nó điểm lần đầu khi mặt trống đồng hiện trong kính tòa nhà Sài Gòn, và ngân lần cuối lúc phim tắt.

Lời kể là giọng một ông người Hà Nội, trầm ấm, hào hùng mà không lên gân. Giọng ấy do máy tạo ra (xem [Lời kể](#lời-kể)).

## Chạy

```bash
scripts/narrator.sh                   # đọc lời kể, chỉ những câu chưa có hoặc vừa đổi chữ, cần card đồ họa → render/sound/voice/
scripts/sound.sh                      # trộn cả phim, chừng 2 phút, chỉ dùng CPU → render/sound/
scripts/sound.sh climax aftermath     # chỉ vài đoạn → render/sound/parts/
python ep01_tran_hung_dao/edit.py draft    # ghép phim, tự lấy bản trộn vào
```

| Tệp trong `render/sound/` | Là gì |
|---|---|
| `mix.wav` | bản trộn cả phim, `edit.py` lấy tệp này |
| `voice/` | từng câu lời kể, trước khi trộn |
| `stems/voice.wav`, `stems/music.wav`, `stems/effects.wav` | lời, trống và nhạc cụ của phim, tiếng động để riêng, chỉnh được trong phần mềm dựng |
| `stems/background.wav` | riêng bus nhạc nền |
| `credits.txt` | từng bản thu, của ai, giấy phép gì |
| `report.txt` | độ lớn đo được của từng đoạn |

Cả phim đo được −17,6 LUFS, đỉnh −1,5 dBTP. To nhất là trận đánh, cú đuổi, đoạn kết và duyệt binh (−14 tới −15), khẽ nhất là lúc nằm chờ (−27). Lời kể ở quanh −18,6, cảnh lặng thì khẽ hơn, nhiều nhất 3 dB.

Mốc giờ lấy từ `storyboard.py` và từ đường bay. Đổi độ dài một cú máy thì chạy lại `scripts/sound.sh`, tiếng đi theo hình. Nếu quên, `edit.py` thấy bản trộn không dài bằng phim thì bỏ tiếng và báo, không ghép lệch.

| Muốn đổi | Sửa ở |
|---|---|
| câu nào nói gì, lúc nào | `storyboard.py`, rồi chạy `scripts/narrator.sh` và `scripts/sound.sh` |
| giọng người kể, cách đọc, chỗ ngắt hơi | `sound/narrator.py` |
| một đoạn nghe gì, to nhỏ ra sao | `sound/score.py`, mỗi đoạn một hàm |
| tiếng trống, chiêng, mõ, đàn tranh | `sound/period_instruments.py` |
| gỗ, nước, tên, lửa, hơi thở, tiếng thét | `sound/foley.py` |
| khung hình của nhát vồ, tiếng thét, cọc xuyên đáy | `sound/moments.py` |

## Nhạc nền

Bản nhạc chủ phim chọn (`music2.m4a`, 190 giây, 124 nhịp một phút, Đô trưởng) chạy thành một bus riêng, không tách nhạc cụ. Chép tệp vào `ep01_tran_hung_dao/sound/music/music2.m4a`; kho công khai nên tệp nhạc không lên git. Chưa có tệp thì `sound.sh` dùng phần nhạc cũ tả ở các mục dưới.

`sound/background.py` cắt bản nhạc ở đầu ô nhịp rồi đặt từng khúc vào phim:

| Đoạn phim | Khúc nhạc |
|---|---|
| mở đầu | cao trào: 35 ô đầu chạy liền, chỗ vỡ ra lần hai trúng tựa phim |
| bản đồ thế giới, gia phả, lời trối, cớ gây chiến, thuyền vua, bên lửa, đóng cọc, bày kế, sau trận | các khúc nhẹ |
| 1258, duyệt binh, phản công 1285, chiến dịch 1287 | các khúc hùng hồn |
| trận Bạch Đằng | hơn 70 giây cuối của bản nhạc, chạy liền: lặng lúc mai phục, dồn lên khi giặc đuổi, vỡ ra lúc cọc xuyên đáy, hợp âm cuối ngân dưới mặt ông rồi im |
| tựa phim cuối | dâng dần dưới lời kể, hợp âm cuối ngân tới hết |

Khi có nhạc nền: nền chiêng, đàn tranh, dây cầu ngân của phần nhạc cũ nghỉ, vì khác giọng; trống đồng nâng 3 nửa cung cho hợp giọng Đô; mõ con nước và trống trận gõ đúng phách của nhạc; trống trong các cảnh chiến tranh đánh to hơn. Ba lần câm hẳn vẫn giữ. Độ to từng đoạn nằm ở `lufs`, `gain` trong `background.py`; trống trận ở `WAR`, `THICK` trong `score.py`.

## Hình dáng: ba hồi chín tiếng

Lệ đánh trống mời anh linh ở đình làng xứ Nghệ. Cả phim đi theo lệ ấy.

| | Lúc | Đánh thế nào |
|---|---|---|
| **Hồi một** | 2:47 duyệt binh | thưa, rồi dồn tới lúc gươm giơ hết tầm; quân thét "Sát! Thát!" |
| **Hồi hai** | 3:53 con nước quay đầu | mỗi tiếng mõ kéo theo một nhát trống |
| **Hồi ba** | 4:14 trận đánh | ống tre gọi thuyền này sang thuyền kia, trống nhận lấy nhịp ấy thành ngũ liên, rồi đổ dồn trong mưa tên |
| **Chín tiếng** | 4:37 tới hết phim | trống đồng, từng tiếng một: bên kia sông · sông đỏ · ngựa đá · ngoài sân nhà ông · bàn tay tượng · mặt nước · chim giữa mặt trời · tựa phim · chữ cuối |

**Đồng hồ của con nước** là một chiếc mõ gỗ. Nó bắt đầu từ nhát vồ đóng cọc cuối cùng ở 1:45, hai giây một tiếng, nhặt dần tới nửa giây một tiếng, và đứt đúng lúc cọc xuyên đáy tàu ở 4:05. Từ đó phim không còn tiếng mõ nào.

**Ba lần câm hẳn.** Người con không trả lời cha (2:20). Dòng sông sau trận (4:31). Ngọn nến vừa tắt (5:14).

**Đàn tranh hỏi rồi trả lời.** Đầu phim bốn nốt đi lên rồi bỏ lửng. Nó trở lại dưới mặt nước khi triều che cọc, và trong mắt ông khi nước quay đầu, lần nào cũng chỉ hỏi. Tới cuối phim mới đi xuống, nốt cuối rơi cùng tiếng trống đúng lúc con chim nằm giữa mặt trời (5:28).

## Từng đoạn

| Từ | Đoạn | Dẫn | Nằm dưới | Rời đi bằng |
|---|---|---|---|---|
| 0:00 | hôm nay | mặt sông và hàng cây lúc máy còn đứng yên, rồi gió, to nhỏ theo tốc độ máy; trống đồng ở 0:43 và 1:16 | dây cầu ngân, lá khô | tiếng trống tựa phim ngân sang quỹ đạo |
| 1:20 | quỹ đạo | gần như không có gì, rồi tiếng rơi | nhát vồ vọng lên trước khi thấy hình | rơi đúng vào nhát vồ |
| 1:32 | đêm đóng cọc | nhát vồ, từng nhát gần tiếng trống hơn | đuốc, bùn, các kíp khác ngừng tay dần | nhát vồ thành trống, mõ giữ nhịp |
| 2:02 | 1251 | hơi thở của người cha | ngọn nến | câm |
| 2:25 | nước lên | nước; hơi thở cuối ở 2:29 | bốn nốt đàn dưới nước | nước khép lại |
| 2:38 | nằm chờ | sự nín lặng | nước vỗ mạn, gỗ kẹt, mõ | ba tiếng cắc gọi trống |
| 2:47 | duyệt binh | trống trận, chiêng | giáp, cờ | tiếng thét tan vào biển |
| 2:59 | tàu giặc | biển | buồm, gỗ rên | về lại thuyền nấp, lặng |
| 3:06 | thuyền vua, mũi sắt | đàn bỏ lửng, rồi tiếng sắt | sương trên nước | tiếng sắt chìm thành tiếng chiêng đáy sông |
| 3:27 | nhử và đuổi | mõ, mái chèo, rồi trống | tên bay, đoàn tàu xé nước | thân tàu trùm kín máy |
| 3:42 | câu hỏi bên lửa | đống lửa, rồi lửa cũng nín | dế | một nốt đàn |
| 3:53 | nước quay đầu | nước, rồi trống theo mõ | tiếng chiêng dâng lên | chỉ còn tiếng mõ |
| 4:05 | trận đánh | cọc xuyên đáy, ống tre, trống | hô, chèo, tên cắm | trống lùi xa khỏi ông, rồi câm |
| 4:31 | sông sau trận | im lặng, ván vỡ chạm nhau | gió nhẹ, quạ xa | tiếng trống đồng |
| 4:46 | ngựa đá | tiếng trống đồng, vó ngựa thật xa | gió trên lăng | vó ngựa tắt khi thấy ngựa đứng yên |
| 4:56 | lời dặn 1300 | hơi thở của chính ông | ngọn nến | hơi dứt, nến tắt, câm |
| 5:16 | trở về | trống đồng, đàn tranh | gió, cánh chim, mặt nước | tiếng thứ chín ngân tới đen |

## Lời kể

Mười một câu kể và bốn câu trích sử, cùng một người đọc. Không có người thật nào đứng sau giọng này: mô hình [VoxCPM2](https://github.com/OpenBMB/VoxCPM) (giấy phép Apache 2.0) nghĩ ra nó từ một dòng tả, ngay trên card đồ họa của máy. **Đăng phim thì phải bật nhãn AI.**

- Giọng mẫu nằm ở `assets/narrator/voice.wav`. Câu nào cũng đọc nối tiếp ngay sau mẫu ấy, nên cả loạt phim là một người.
- Mỗi câu đọc nhiều lượt rồi chọn một. Người dựng không nghe được nên chọn theo số đo: máy nghe chữ (Whisper) nhận ra từng tiếng rõ tới đâu, nhịp đọc, cao độ, độ giống giọng mẫu. Tai của chủ phim mới là chốt cuối.
- Bảng `READING` trong `narrator.py` giữ lượt đã chọn và chỗ ngắt hơi của từng câu. Sửa chữ ở `storyboard.py` thì sửa cả ở đó, rồi chọn lại lượt bằng `scripts/narrator.sh try <câu>`.
- Dưới lời, nhạc và tiếng động hạ xuống vừa đủ để lời nổi hơn 11 dB (cảnh chiến tranh có nhạc nền thì chừng 8 dB), sâu nhất là hạ 10 dB; nhạc và trống có thể nhường thêm. Nhát trống rơi trước câu vẫn giữ nguyên sức.

## Căn cứ

Bản dịch trong bảng là của dự án.

| Tiếng | Nguồn | Nói gì |
|---|---|---|
| Trống đồng | Trần Phu, [陳剛中詩集 q.2](https://zh.wikisource.org/wiki/陳剛中詩集_(四庫全書本)/卷2), đi sứ 1293 | câu thơ ở đầu trang |
| Ống tre gọi quân | như trên | 呼集儔類則以大竹截為筒叩之雖逺亦聞: gọi họp nhau thì chặt tre lớn làm ống mà gõ, xa cũng nghe |
| Trống da trăn | như trên | cạo vảy, lấy da lưng bịt mặt trống rộng mấy thước, nhạc người Giao xếp nó hàng đầu |
| Thuyền chèo nhanh | như trên | ba mươi người chèo, có thuyền tới trăm người, đi nhanh như bay |
| Đàn tranh | như trên; Lê Tắc, [安南志畧 q.1](https://zh.wikisource.org/wiki/安南志畧/卷一) | tiệc ở điện Tập Hiền có tỳ bà, tranh; tiểu nhạc có tranh |
| Mưa tên | Nguyên sử q.166, trong [01_sources.md](01_sources.md) | 矢下如雨 |
| Cao độ của trống đồng | L. M. Nickerson, [luận văn Đại học Northern Illinois, 1999](https://huskiecommons.lib.niu.edu/allgraduate-thesesdissertations/5284) | một trống Karen ngân quanh 330, 277, 247 và 55 Hz |

Từ bốn âm ấy ra năm nốt của cả phim: E F♯ A B C♯. Tựa vào E thì nghe hơi Bắc (hôm nay, duyệt binh), tựa vào F♯ thì hơi Nam (đêm, chiến trận).

**Có thật nhưng không chứng minh được là thời Trần**

- *Ngũ liên*: hồi trống năm tiếng một, để [báo động hoặc thúc giục](https://vi.wiktionary.org/wiki/ngũ_liên). Câu ca dao có nó nhắc tới súng, nên muộn hơn nhà Trần.
- *Ba hồi chín tiếng*, *trống sắp* dồn như vó ngựa: [lệ trống tế Yên Thành](https://dbndnghean.vn/kich-co-dong-than-trong-nhip-trong-te-yen-thanh-18852.htm), xứ Nghệ, ghi lại thời nay.
- Tên các bậc *hò xự xang xê cống* và cách gọi hơi Bắc, hơi Nam.

**Đã tránh**: đàn bầu, dàn dây, hợp xướng, kèn đồng phương Tây.

**Tưởng tượng**: quân thét thành tiếng "Sát! Thát!" (sử chép họ thích hai chữ ấy vào tay), giai điệu đàn tranh, nhịp trống từng cảnh.

## Tiếng nào là thật, tiếng nào thế chỗ

Đàn tranh là đàn tranh thật. Các tiếng dưới đây làm từ nhạc cụ khác, vì chưa tìm được bản thu nào vừa đúng vừa được phép dùng:

| Trong phim | Thật ra là |
|---|---|
| trống đồng | trống lớn và chiêng, cho ngân ở đúng bốn âm đã đo |
| trống da trăn | trống dùi bọc lớn của một bộ gõ thu mẫu |
| mõ, ống tre | trống gỗ khoét |
| chiêng | chiêng dàn nhạc, hạ giọng cho đúng nốt |
| "Sát! Thát!" | 60 tới 110 giọng đơn chồng lên nhau, mỗi người một cao độ. **Đây là chỗ yếu nhất**, nên trống và giậm chân gánh phần lớn |

Muốn thay tiếng thét: thu 5–10 người hô "Sát!" rồi "Thát!" ngoài trời, mỗi người vài lần, bằng điện thoại cũng được.

## Giấy phép

Không bản thu nào bắt buộc ghi công, giọng người kể cũng không. Phần lớn là CC0. Gió, sóng, dế, lửa trại nằm trong kho moodist, theo giấy phép Pixabay hoặc CC0: dùng trong phim thì được, tách ra phát tán thành tệp tiếng riêng thì không. Danh sách đầy đủ ở `render/sound/credits.txt`.

## Đã thử và hỏng

Đo bằng bộ nhận dạng âm thanh YAMNet, vì người dựng không nghe được.

- Gió, nước đặt dưới trống chưa đủ khẽ thì cả đoạn trống nghe ra động cơ. Chỗ trống dẫn, nền phải gần như tắt.
- Trống đánh quá năm nhát một giây kéo dài: tiếng máy nổ. Hồi trống mưa tên nhanh hơn thế nhưng chỉ 1,7 giây.
- Sáu mươi mũi tên bay trong 1,7 giây: tiếng máy. Nhận ra mưa tên nhờ tiếng cắm vào gỗ, nên cho cắm nhiều, bay ít.
- Bản thu ngựa phi nghe ra tiếng cào. Vó ngựa trong phim là trống.
- Phần lớn bản thu "bùn" nghe ra tiếng lợn, vài bản thu "tóe nước" nghe ra tiếng pháo. Các bản dùng được ghi ngay trong `foley.py`.
- Tả giọng người kể bằng tiếng Việt: ra giọng nữ. Tả bằng tiếng Trung mới ra giọng nam trầm.
- Đọc từng câu rời, chỉ đưa giọng mẫu cho máy bắt chước: chữ đầu câu nhòe đi (*cha*, *con*, *ít*). Đọc nối tiếp sau giọng mẫu thì hết.
- Dấu ba chấm cho ngắt hơi dài, nhưng ở câu trích dài có lượt máy tự thêm chữ vào chỗ ngắt. Câu ấy dùng dấu phẩy.
