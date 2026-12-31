# Mẫu vật lịch sử Bạch Đằng 1288 và cách dựng lại

Lập ngày 2026-12-28 trước khi dựng, cập nhật cùng ngày cho khớp với bảng dựng mới. Dùng cho cú máy rơi từ quỹ đạo và cho mọi cảnh lịch sử trên cùng địa hình. Tên cảnh trong bài là tên nguồn khung trong `storyboard.py` (ví dụ `ship_strikes`: tàu Nguyên mắc cọc).

**Bậc nguồn** theo `01_sources.md`: A chính sử, B khảo cổ/khoa học, C báo chính thống, D chỉ để dò đường.
**Trạng thái:** ● có trong bản preview · ◐ có, còn đơn giản · ○ chưa dựng, để bản sau.

## 1. Cọc gỗ

| # | Mẫu vật | Số đo đã công bố | Cách dựng | |
|---|---|---|---|---|
| 1 | **Bãi Yên Giang** (cửa sông Chanh; khai quật 1958, 1969, 1976, 1984, 1988) | Bãi 118 × 20 m. Cọc lim, táu, **còn nguyên vỏ**, dài 2,6–2,8 m, ø 20–30 cm, đoạn đẽo nhọn 0,5–1 m là đầu **cắm xuống**, cách nhau khoảng 1 m [1][2] | 1.836 cọc trong ô 118 × 20 m, cách trung bình 1,05 m, xô lệch ngẫu nhiên, bỏ trống ~17% như cọc đã gãy mất; thân có vỏ, hơi cong. Số cọc là **suy từ khoảng cách**, không phải số đếm. Hướng trục dài của bãi (phương vị 285°) là **giả định** | ● |
| 2 | **Bãi Đồng Vạn Muối** (cửa sông Rút; khai quật 2005) | Cọc thân và cành, ø 7–10 cm, vạt nhọn 25–30 cm, cách 40–60 cm, có chỗ 10–30 cm; cắm đứng lẫn cắm xiên [2]. Báo chí có nơi ghi ø tới 30 cm | Cọc mảnh ø 7–10 cm, cách ~50 cm, khoảng 4/10 cắm xiên. Cảnh `stake_types` (chưa dùng trong bản dựng hiện tại). Dựng một mảnh ~9 × 6 m, không phải cả bãi | ◐ |
| 3 | **Bãi Đồng Má Ngựa** (cửa sông Kênh; 2009–2010) | Bãi 70 × 30 m; năm 2010 ghi được 55 cọc; ø cỡ 6, 12, 20 cm; **hai dãy cọc xiên châu đầu vào nhau**, có đoạn dày như tường; chân cọc có khấc; nhiều loại gỗ, không chỉ lim [3] | Hai dãy xiên châu đầu, ba cỡ đường kính, dài ~19 m. Góc xiên 29–36° là **phỏng đoán**. Cảnh `stake_types` (chưa dùng). Chưa có khấc ở chân cọc | ◐ |
| 4 | **Bãi Cao Quỳ** (Thủy Nguyên; 2019–2020) | 27 rồi 37 cọc, ø 26–46 cm, có mộng luồn dây; C14 công bố 1270–1430 [4]. Niên đại và công dụng **còn tranh luận** [5] | Không dựng thành "bãi cọc 1288" khi giới khảo cổ chưa thống nhất | ○ |
| 5 | **Bãi Đầm Thượng** (2020) | 37–38 cọc, dài nhất 2,87 m, ø lớn nhất 32 cm; hai lần đo C14 lệch nhau ít nhất 3 thế kỷ [6] | Không dựng, cùng lý do | ○ |

**Cỏ phủ đầu cọc:** Toàn thư q.5 chép 王已植樁於白藤，覆叢草其上 (vương đã cắm cọc ở Bạch Đằng, phủ cỏ rậm lên trên). Các cảnh bãi cọc cho khoảng 2/3 số cọc cao có túm cỏ dài vắt qua đầu. Loại cỏ, độ dài và cách buộc là **phỏng đoán**. Cảnh hạ từ quỹ đạo chưa có cỏ.

Ba điểm khác với hình ảnh quen thuộc trên phim, tranh:
- **Không bịt sắt.** Không tài liệu khai quật nào tôi đọc được nhắc tới mũi sắt. Chuyện cọc bịt sắt nằm trong đoạn sử về trận 938.
- **Đầu nhọn là đầu cắm xuống bùn.** Phần trên của cọc đã mục gãy [7], nên không ai biết chắc đầu trên được đẽo ra sao. Bản dựng cho đầu trên vát chéo: đây là **phỏng đoán**.
- **Cọc cao bao nhiêu trên mặt bùn là phỏng đoán.** Bản dựng lấy 1,3–2,1 m trên mặt bùn, 0,5–1 m dưới bùn, nên dài hơn phần còn lại 2,6–2,8 m ở một số cọc.

## 2. Địa hình, nước, trời ngày 9-4-1288

| # | Dữ kiện | Căn cứ | Cách dựng | |
|---|---|---|---|---|
| 6 | Núi, đồi, bờ biển | Mô hình độ cao vệ tinh (SRTM ~30 m) + độ sâu biển ETOPO1/GMTED, bộ Terrain Tiles | Đặt lên mặt cầu bán kính 637,1 đơn vị, độ cao thật, không phóng đại. Núi đá Tràng Kênh mang hình dạng **ngày nay**, đã bị khai thác đá | ● |
| 7 | Sông | Mép nước OpenStreetMap **ngày nay** | Giữ dòng chính, bề rộng hiện đại. Riêng bờ sông Chanh sát bãi cọc được dời ~300 m để bãi nằm trong lòng sông, vì người khai quật kết luận chỗ này là lòng sông cổ | ◐ |
| 8 | Sông Kênh, sông Rút cổ (nay là đầm, ruộng) | Hố khai quật Đồng Má Ngựa: lòng sông cổ, bờ đông cao hơn, dốc ~1 m [3] | Chưa mở lại lòng cổ | ○ |
| 9 | Bãi triều, rừng ngập mặn | Phấn hoa cây ngập mặn, vỏ hà, trầm tích cát bột ở Đồng Má Ngựa [3] | Bỏ đê, đầm tôm, khu công nghiệp, cầu, phố: vùng thấp dưới ~5 m thành bãi bùn, lạch triều và rừng ngập mặn, đủ trong vòng ~13 km rồi nhạt dần tới ~25 km. Cây gần máy là cây bụi **thay thế** (*Searsia lucida*, mẫu có sẵn), chưa phải đước, sú, vẹt. Ngoài 25 km màu đất là ảnh vệ tinh năm 2016, đã làm mờ nhà cửa | ◐ |
| 10 | Mực nước | Tính theo trạm Đồ Nghi cho ngày 8/3 âm lịch: cao nhất **+1,52 m**, thấp nhất **−1,43 m** [3, chú thích 3] | Cảnh hạ xuống lúc nước gần kiệt: −1,4 m. Cảnh `ship_strikes` nén 9 giờ 30 → 17 giờ vào khoảng 5,5 giây, nước rút từ +0,86 m xuống −1,38 m; phim chỉ dùng hai giây đầu, lúc tàu khựng lại. Đường cong lấy dạng hình sin một con nước mỗi ngày giữa hai mức trên; **giờ đỉnh triều 5 giờ 36 là giả định** | ● |
| 11 | Triều cường hay triều kém | **Còn tranh luận**: Nguyễn Ngọc Thụy (1964) cho là nước cường; bài Tia Sáng tính ra gần thượng huyền, Mặt Trăng ở viễn địa [8]. Tôi tính lại: Mặt Trăng cách ~404.660 km, pha ~78°, khớp phần thiên văn của bài sau | Phim không nói "triều cường", chỉ nói "triều rút" như Toàn thư | ● |
| 12 | Nắng | Tính cho 9-4-1288 lịch Julius tại Quảng Yên: 15 giờ mặt trời ở phương vị 263,6°, cao 45,4°; 17 giờ 30 ở 277,3°, cao 10,4° | Trong 20 giây hạ xuống, giờ trôi từ 15 giờ đến 17 giờ 30, nắng đi đúng đường này. Toàn thư không ghi giờ triều rút; Nguyên sử ghi đánh từ giờ Mão đến giờ Dậu, nên 17 giờ 30 là **chọn trong khoảng ấy**. Đĩa mặt trời to hơn thật ~7 lần (phần "mơ") | ● |
| 13 | Mây "ngày hôm đó" | **Không có dữ liệu** cho năm 1288 | Thay bằng mây thật do vệ tinh NASA VIIRS chụp ngày **16-4-2025**. Ngày 9-4-1288 theo lịch Julius ứng với 16-4 lịch Gregorius, nên đây là cùng ngày trong năm. Vị trí, độ dày, nếp mây là thật; bề cao được phóng to. Mây bông rời quanh cửa sông và mây tích ở chân trời là phần "mơ" | ● |
| 14 | Sao | Danh mục sao Yale (9.096 sao), xoay về bầu trời chiều 9-4-1288 tại Quảng Yên | Vị trí tính theo ngày giờ; thấy sao giữa ban ngày, bụi sao nền và dải ngân hà màu là phần "mơ" | ● |

## 3. Thuyền và vật mang theo

| # | Mẫu vật | Số đo đã công bố | Cách dựng | |
|---|---|---|---|---|
| 15 | **Xác tàu Nguyên ở Takashima** (Nhật Bản, hạm đội 1281) | Tàu số 1 ước dài 27 m; tàu số 2 ước dài 20 m [9] | 11 tàu theo mẫu 27 m của tập 1, một số mắc cạn; số lượng và vị trí là dàn cảnh. Ở Bạch Đằng **chưa tìm thấy xác tàu nào** [3], nên đây là suy từ hạm đội cùng thời. Cột buồm, lầu thuyền là phỏng đoán | ◐ |
| 16 | Mớn nước tàu Nguyên | ~2,5 m, theo Nguyễn Việt [3, chú thích 4] | Bãi cọc nằm ở cao độ khoảng −1,6 m, đầu cọc từ −0,3 đến +0,5 m. Mẫu tàu trong phim ngập 1,85 m, **nông hơn** số 2,5 m này; ở +0,86 m nó lọt vào bãi, chạm cọc rồi kẹt lại khi nước rút. Tàu ngập 2,5 m thì phải vào lúc nước cao hơn +0,9 m | ◐ |
| 17 | **Mái chèo gãy** Đồng Má Ngựa 2010 | Của thuyền nhỏ; bài không ghi kích thước [3] | Lấy làm căn cứ cho thuyền chèo Đại Việt, cỡ ước lượng | ○ |
| 18 | Neo gỗ–đá Takashima, neo gỗ sông Hồng | Neo đá granit Phúc Kiến [10] | Neo gỗ hai ngạnh, hai thỏi đá làm ngáng, treo ở mũi tàu Nguyên trong cảnh `ship_strikes`. Kích thước ước lượng | ◐ |
| 19 | Đạn gốm nổ (Takashima) | Có hiện vật từ xác tàu 1281 [10] | Chỉ dùng cho tàu Nguyên. Chưa thấy ở Bạch Đằng, phải ghi rõ khi lên hình | ○ |
| 20 | Vồ đóng cọc (Yên Giang 1976) | Đoạn gỗ được **đoán** là vồ [3] | Cảnh đóng cọc | ○ |
| 21 | Gốm men trắng ngà, men nâu thế kỷ 13–14; mảnh men ngọc Tống (Đồng Má Ngựa) | 107 mảnh sành, gốm, nhiều niên đại [3] | Đồ dùng trên thuyền Đại Việt | ○ |
| 22 | Xích sắt chắn sông | Đoạn Toàn thư chép trận 1288 không nhắc tới. Chữ "xích sắt" trong Toàn thư nằm ở chuyện khoảng năm 1241–1242, khi phía Tống chặn sông. Không có hiện vật ở Bạch Đằng | **Không dựng** | – |
| 23 | Trong khoang tàu Nguyên | Xác tàu Takashima có vách ngăn kín nước, ván đóng đinh sắt, và rất nhiều vò chứa đủ cỡ, làm vội và thô [10] | Cảnh `ship_hold`: một khoang có vách ngăn, hàng vò sành dọc mạn. Khoang dựng **dài hơn thật** (khoảng 7 m) để thấy đủ người và cọc; màu men, cách xếp vò, bao lương, thang, đèn là phỏng đoán | ◐ |

## 4. Đường sáng trên bản đồ

Các sợi sáng vẽ hướng hành quân, không phải di tích. Tuyến sông theo tim sông OpenStreetMap ngày nay.

| Sợi | Tuyến | Căn cứ |
|---|---|---|
| Hồng: quân Nguyên rút | Vạn Kiếp → Kinh Thầy → Đá Bạc → Bạch Đằng | Toàn thư, Nguyên sử ghi rút theo đường thủy tới Bạch Đằng. Nhánh sông cụ thể là **suy luận** của người nghiên cứu |
| Vàng: từ Sài Gòn ra Bạch Đằng | Men theo đường cái quan, vẽ lại dáng chữ S | Dẫn mắt người xem **hôm nay** từ chỗ đặt tượng tới chỗ xảy ra trận đánh, không phải đường hành quân |
| Hồng: ba đường quân Nguyên vào năm 1287 (đang tắt, bật bằng `routes=1`) | Đường thủy ven biển Đông Bắc; đường bộ Lạng Sơn → Vạn Kiếp → Thăng Long; đường Vân Nam theo sông Hồng | Hướng chung theo Toàn thư, Nguyên sử. Các điểm gãy giữa đường là **vẽ phỏng** |
| Vàng: thủy quân Đại Việt | Sông Giá và sông Chanh → cửa Bạch Đằng | Vị trí phục binh theo truyền thống địa phương và sách hiện đại, **không có hiện vật** |

Màu rực (đất xanh ngọc, biển nông và sông phát sáng lam ngọc, viền khí lam–tím–hồng) là **ánh sáng mơ** của riêng cú máy từ quỹ đạo, không phải màu thật. Bản dựng hiện tại chỉ dùng 276 khung đầu của cú này, rồi cắt thẳng xuống bãi cọc ban đêm.

**Dáng nước nhìn từ quỹ đạo.** Cú máy mở bằng trọn nước Việt Nam **ngày nay** để người xem biết khúc sông nằm ở đâu. Năm 1288 Đại Việt mới tới khoảng bắc Quảng Trị; hai châu Ô, Lý về sau, năm 1306.

- Bờ biển là thật, theo bản đồ nước và độ sâu. Biên giới trên đất liền ghi tay theo các mốc địa lý trong `earth/country_map.py`, sai số cỡ 5–10 km, nên chỉ hiện thành quầng sáng mềm và tắt dần khi máy hạ.
- Hoàng Sa, Trường Sa là các chấm sáng đặt đúng tọa độ nhưng **phóng to** cho thấy được; đảo thật nhỏ hơn một điểm ảnh ở độ cao này.
- Mây rẽ ra trên nước ta là **mơ**. Trong ảnh thật ngày 16-4-2025, mây che phần lớn.

## 4b. Người Đại Việt: cái gì có căn cứ, cái gì tưởng tượng

Không có chân dung đương thời của Trần Hưng Đạo, Yết Kiêu, Dã Tượng hay hai vua. **Mọi gương mặt, vóc dáng, cử chỉ là phục dựng nghệ thuật**, cố ý oai phong theo yêu cầu của phim.

| Chi tiết trên phim | Căn cứ | Phần tưởng tượng |
|---|---|---|
| Lính xăm rồng ở ngực, bụng, đùi | Toàn thư: 國初軍士皆渾刺龍文於腹背及兩髀，謂之采龍 (đầu triều, quân sĩ đều xăm hình rồng ở bụng, lưng và hai đùi) | Nét vẽ con rồng |
| Hai chữ 殺韃 (Sát Thát) trên cánh tay | Toàn thư q.5, năm 1285: 皆墨刺殺韃二字於臂 | Kiểu chữ, bên tay nào, chỗ xăm và chiều đọc. Phim xăm mặt trước bắp tay, chữ đọc xuôi khi giơ tay, để người xem đọc được |
| Cởi trần, đóng khố, chân đất, tóc ngắn hoặc búi | Tranh cuộn *Trúc Lâm đại sĩ xuất sơn đồ* (1363) vẽ người hầu chân đất, tóc ngắn | Khăn đỏ, màu dây lưng |
| Áo giao lĩnh tay rộng, đai có tấm trang trí, mão vàng nhỏ trên búi tóc của vua | Cùng tranh cuộn trên | Màu, hoa văn, chất vải |
| Giáp của Hưng Đạo Vương | Tượng Kim Cương chùa Đọi Sơn (thời Lý), sớm hơn trận đánh hơn 160 năm | Áo choàng đỏ, tỉ lệ các mảnh giáp. **Chưa có cố vấn cổ phục duyệt** |
| Cờ 破強敵報皇恩 | Toàn thư chép là chữ trên cờ của Trần Quốc Toản | Phim cho cờ này xuất hiện ở lễ duyệt binh 1284: **dàn cảnh** |
| Lọng vàng ria đỏ trên thuyền hai vua | – | Kiểu lọng, màu |
| Bục duyệt binh, đội hình, trống lớn ở Đông Bộ Đầu | Toàn thư chỉ ghi có cuộc duyệt lớn (大閲於東步頭) | Toàn bộ cách bày |

## 4c. Chim Lạc trong đoạn mở đầu (biểu tượng, không phải hiện vật dựng lại)

Một con chim Lạc bay cùng máy quay qua Sài Gòn chiều nay. Suốt đoạn cầu và khúc rẽ không có dấu hiệu nào của nó; tới tòa nhà gương ven sông, máy quay góc nhìn sang mặt kính, nó mới hiện ra trong đó: một đám bụi sáng hình chim, sau lưng là vầng sáng hình mặt trống đồng. Rời tòa nhà thì chỉ còn bóng nó trên mặt đường. Ở cú cuối phim nó ra khỏi gương: lướt trên mặt sông rồi dang cánh giữa mặt trời, như hình chim trên mặt trống. Đây là hình ảnh tượng trưng, không có chuyện sử nào đi kèm.

- **Mặt trống:** theo trống Ngọc Lũ I: ngôi sao 14 cánh, vành chim có 18 con đang bay [11]. Trên trống thật vành ấy còn 18 con đang đậu, xen giữa các con bay; phim **lược bỏ**. Các vành răng cưa, vòng tròn chấm giữa là rút gọn, không đúng số vành thật.
- **Chiều bay:** ngược chiều kim đồng hồ, như trên trống [12].
- **Tên "chim Lạc"** do Đào Duy Anh đề xuất trong thế kỷ 20; nó là loài gì thì **còn tranh luận**: cò trắng, hạc, sếu, cồng cộc [13][14]. Phim dùng chim như biểu tượng, lời kể không nói gì về loài.
- **Thành phố:** hình khối nhà theo số đo, nhưng nắng vàng, sương, lá đỏ cam là tưởng tượng; đường vắng xe và người là chủ ý. Nắng chiếu từ phía tây, thấp hơn và gắt hơn lúc chụp ảnh tham chiếu, để tượng hiện lên ngược sáng. Ở ô kính chim soi bóng, hai ba nẹp dọc của tòa Riverfront Financial Centre được **bỏ đi**, và kính ở đây lẫn tòa Riverbank Place sáng hơn thật để thấy rõ bóng.

## 4d. Từng cảnh lịch sử: chỗ nào có nguồn, chỗ nào dàn dựng

| Cảnh (nguồn khung) | Có nguồn | Phim tự thêm |
|---|---|---|
| Đóng cọc ban đêm (`stake_driving`, `stake_field`, `general_waiting`, `tide_rising-bare`) | Toàn thư q.5: *trước đó* vương đã cắm cọc, phủ cỏ lên trên | **Đêm, lửa đuốc, số người, sàn ván kê cho người vung vồ, việc ông có mặt**. Sử không ghi đóng cọc ngày nào, giờ nào. Phim cho làm lúc nước cạn ban đêm vì chỉ khi ấy bãi mới trơ ra; trăng thượng tuần ở phía tây là tính theo lịch |
| Nước lên che cọc (`tide_rising`) | Mực nước theo trạm Đồ Nghi (mục 10) | Một chỗ đứng cố định, giờ đỉnh triều |
| Lời trối của cha, 1251 (`father_room`, `father_hands`, `father_son`) | Toàn thư q.6: cha cầm tay con mà trối; con để trong lòng nhưng không cho là phải. Việc cha "hận vua": sử chép An Sinh vương có hiềm khích từ trước với vua, trong lòng uất ức | Nhà bên hồ sen, ban đêm, một ngọn nến. Sử không tả nơi chốn. Giường, chiếu cói, chăn gấm hoa nhỏ là đồ dùng phỏng theo lối cổ, không theo hiện vật nào |
| Phục binh sáng sớm (`dawn_ambush`) | Toàn thư, Nguyên sử: có phục binh, đánh từ giờ Mão | Chỗ nấp trong rừng đước, sương |
| Duyệt binh 1284, chữ Sát Thát (`parade`, `tattooed_ranks`) | Xem mục 4b và `01_sources.md` | Bục, hàng ngũ, động tác giơ gươm, tiếng thét |
| Hạm đội ngoài biển (`fleet_at_sea`) | Toàn thư q.5: thủy quân Nguyên kéo vào từ đường biển | Số tàu trong khung hình |
| Hai vua lánh giặc, cây gậy bịt sắt (`royal_boat`, `iron_tip`, `under_hull-sinking_tip`) | Toàn thư q.5: ông theo hầu, tay cầm gậy có bịt sắt, ai cũng liếc nhìn; ông rút mũi sắt ném đi, chỉ chống gậy không | Chỗ xảy ra là trên thuyền; mũi sắt rơi xuống nước. Hình mũi sắt (nhọn dài, có gờ, ống tra cán) là phỏng đoán |
| Nhử giặc (`decoy`, `pursuit`) | Toàn thư q.5: nhân lúc triều lên thì khiêu chiến rồi giả thua | Khoảng cách, số thuyền; sương tan đúng lúc đoàn tàu tới; người lính ở lái buông phát tên đầu |
| Hỏi hai gia nô (`campfire`) | Toàn thư q.6 chép câu hỏi và câu trả lời; ông cảm động rơi nước mắt | Bên đống lửa, ban đêm, năm nào: sử không ghi. Phim chọn đêm rằm tháng Giêng năm Đinh Hợi (2/3/1287) để có trăng thật: phương vị 103°, cao 21° lúc 20 giờ 24 |
| Triều cao, tàu qua bãi cọc (`under_hull-gliding`) | Toàn thư q.5: giặc đuổi theo lúc triều lên, nước rút mới mắc cọc | Khoảng hở chừng một gang tay giữa sống tàu và đầu cọc. Tàu trong phim ngập nước 1,85 m, chỉ lọt qua chỗ cọc thấp, nên cọc nằm đúng đường tàu đi được dựng thấp hơn các cọc quanh đó |
| Tàu mắc cọc (`under_hull`, `ship_hold`, `ship_strikes`, `hull_on_stakes`) | Toàn thư: nước rút, thuyền giặc mắc cả lại | Cọc xuyên vào thân tàu nhìn từ dưới nước; cả cảnh trong khoang (hình khoang, chỗ thủng, người thủy thủ, ngọn đèn): sử không tả |
| Ông ra lệnh, phục binh đánh ra (`general_order`, `ambush_closes`, `arrow_storm`) | Nguyên sử: thuyền đối phương tập trung lớn, tên bắn như mưa | Ông đứng trên thuyền chỉ gươm. **Sử không ghi ông đứng ở đâu trong trận** |
| Sông đỏ (`red_river`) | Toàn thư q.5: nước sông vì thế đỏ hết | Mức độ đỏ là lời sử, phim để nước đỏ sẫm trong nắng tắt, không quay cận xác người |
| Ngựa đá lấm bùn (`stone_horses`) | Toàn thư q.5: dâng tù binh ở Chiêu Lăng, chân ngựa đá đều dính bùn. Chiêu Lăng là lăng Trần Thái Tông, vị vua mà cha ông hiềm khích | Hình dáng ngựa, hàng ngựa. Sử **không** nói chính ông dâng tù binh, nên lời kể cũng không nói vậy |
| Lời dặn cuối, 1300 (`last_counsel`) | Toàn thư q.6: vua tới nhà hỏi kế; ông trả lời "khoan thư sức dân…" | Nhà bên hồ sen, bờ đầm có cây, sương trắng, ngọn nến cháy tàn rồi tắt, tấm chăn chàm trơn, bàn tay mở. Sử ghi ông đang ốm nằm; phim cho ông ngồi tựa, tóc râu bạc trắng |
| Bức tượng chỉ xuống mặt nước (`ending`) | Tượng thật ở công trường Mê Linh chỉ tay về phía sông | Ý nghĩa "ông chỉ con nước" là **cách hiểu của phim**, không phải lời của tác giả tượng |

## 5. Vị trí

- Gốc tọa độ là bãi Yên Giang, đặt ở 20,9362° B, 106,7805° Đ. Không nguồn nào tôi tìm được ghi tọa độ, nên vị trí đặt theo mô tả "cửa sông Chanh" và ảnh vệ tinh; **sai số có thể vài trăm mét**.
- Đồng Má Ngựa cách Đồng Vạn Muối khoảng 1 km về phía nam [1].
- Có ý kiến cho rằng trục sông năm 1288 lệch về tây vài trăm mét, lòng hẹp và nông hơn nay, và bãi cọc chính nằm ngang dòng chủ lưu nhưng đã bị nhổ sau trận. Đây là **giả thuyết**, chưa đưa vào mô hình.

## 6. Bản preview chưa có

- Lòng cổ sông Kênh và sông Rút. Bãi Vạn Muối, bãi Má Ngựa mới có một mảnh nhỏ trong cảnh `stake_types`.
- Đước, sú, vẹt đúng loài.

## 7. Cần người có chuyên môn duyệt

1. Tọa độ ba bãi cọc và bản vẽ hiện trạng: hỏi Bảo tàng Quảng Ninh hoặc Viện Khảo cổ học.
2. Hình dạng đầu trên của cọc.
3. Lòng cổ sông Kênh, sông Rút.
4. Kết quả C14 của Cao Quỳ.

## Nguồn

1. [Cục Di sản văn hóa: Di tích lịch sử Bạch Đằng](http://dsvh.gov.vn/di-tich-lich-su-bach-dang-2960) (B)
2. [Wikipedia tiếng Việt: Khu di tích lịch sử Bạch Đằng](https://vi.wikipedia.org/wiki/Khu_di_t%C3%ADch_l%E1%BB%8Bch_s%E1%BB%AD_B%E1%BA%A1ch_%C4%90%E1%BA%B1ng) (D; số đo Vạn Muối và ø cọc Yên Giang mới chỉ có ở đây, cần tìm báo cáo gốc)
3. [Lê Thị Liên, Nguyễn Thị Mai Hương, Pham, Staniforth, Delgado, Kimura, Sasaki 2011: Understanding the Bach Dang Battlefield from recent research results](http://www.themua.org/collections/files/original/5e157c40d79e134549522b0c1a16c8ed.pdf) (B, nguồn chính)
4. [Báo Hải Phòng: kết quả khai quật Cao Quỳ](https://baohaiphong.vn/hai-phong-bai-coc-go-duoc-khai-quat-thuoc-tran-chien-bach-dang-lan-thu-3-nam-1288-232758.html) (C)
5. [Tuổi Trẻ: Bãi cọc Cao Quỳ có phải là nơi chống quân Nguyên?](https://tuoitre.vn/bai-coc-cao-quy-co-phai-la-noi-chong-quan-nguyen-20200929213713913.htm) (C)
6. [Đại Đoàn Kết: Chưa xác định được niên đại bãi cọc Đầm Thượng](https://daidoanket.vn/chua-xac-dinh-duoc-nien-dai-bai-coc-dam-thuong-10167454.html) (C)
7. [Bảo tàng Lịch sử quốc gia: Tìm hiểu về những chiếc cọc Bạch Đằng](https://baotanglichsu.vn/vi/Articles/3096/18594/tim-hieu-ve-nhung-chiec-coc-bach-djang-nam-1288-hien-djang-trung-bay-o-bao-tang-lich-su-quoc-gia.html) (B)
8. [Tia Sáng: Trận Bạch Đằng năm 1288, có triều cường hay không?](https://tiasang.com.vn/khoa-hoc-cong-nghe/tran-bach-dang-nam-1288-co-trieu-cuong-hay-khong-29836) (C)
9. [Nippon.com: xác tàu Takashima](https://www.nippon.com/en/articles/-/13795) (C)
10. [Archaeology Magazine 2003: Relics of the Kamikaze](https://archive.archaeology.org/0301/etc/kamikaze.html) (C)
11. [Mytour: Trống đồng Ngọc Lũ I](https://mytour.vn/vi/blog/bai-viet/trong-dong-ngoc-lu-i.html) (D; số cánh sao, 18 chim bay và 18 chim đậu, 16 vành)
12. [VOV: Google vinh danh trống đồng Đông Sơn nhưng vẽ sai chiều họa tiết](https://vov.vn/van-hoa-giai-tri/google-vinh-danh-trong-dong-dong-son-nhung-ve-sai-chieu-hoa-tiet-951246.vov) (C; dẫn lời PGS.TS Tống Trung Tín: hoa văn ngược chiều kim đồng hồ)
13. [Đại Đoàn Kết: Biểu tượng chim Lạc trên trống đồng Đông Sơn](https://daidoanket.vn/bieu-tuong-chim-lac-tren-trong-dong-dong-son-10260921.html) (C)
14. [Báo Hà Tĩnh: "Lạc" trong "chim lạc" là gì?](https://baohatinh.vn/lac-trong-chim-lac-la-gi-post315949.html) (C; mới xem qua kết quả tìm kiếm, chưa đọc được toàn bài)

**Dữ liệu bản đồ:** Sentinel-2 cloudless 2016 của EOX (CC BY 4.0, chứa dữ liệu Copernicus Sentinel đã chỉnh sửa) · NASA Blue Marble và VIIRS qua NASA GIBS · Terrain Tiles (AWS Open Data: SRTM, GMTED2010, ETOPO1) · © những người đóng góp OpenStreetMap (ODbL) · Yale Bright Star Catalogue · vật liệu, cây, bầu trời Poly Haven (CC0).
