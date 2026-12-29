"""Bảng dựng tập 1: "Con nước Bạch Đằng". Chỗ duy nhất quyết định thứ tự, độ dài, lời kể và chữ trên hình.

Người ấy phải chọn giữa: lời cha trối và lời thề với nước.
Câu hỏi trong phút đầu, bằng hình: bức tượng đang chỉ cái gì?
Hình cuối trả lời: mặt nước đang chảy. Con nước che cọc, cũng như ông che lời cha; nước rút thì cả hai cùng lộ.

Ba mạch: today (hôm nay) · tide (một đêm và một ngày năm 1288, đồng hồ là mực nước trên thân cọc)
· life (một đời, 1251 tới 1300, đồng hồ là ngọn nến).

Nguồn khung: "<cảnh>-<góc máy>" theo scenes/history/camera_setups.py; chỉ "<cảnh>" là góc mặc định trong scenes/history/stage_*.py.
Kiểm: python ../.claude/skills/nolan-epic-style/scripts/check_edit.py storyboard.py"""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from shotlist import FPS, Shot, card, mark, needed, place, quote, say, spoken, timeline  # noqa: E402,F401

TOAN_THU_5 = "Đại Việt sử ký toàn thư, Bản kỷ q.5"
TOAN_THU_6 = "Đại Việt sử ký toàn thư, Bản kỷ q.6"
HERO = "Trần Hưng Đạo"  # phim không gọi tên ông trong lời kể, nên tên phải nằm ngay ở tựa
SERIES = "Những con đường mang tên người  ·  Tập 1"

# ------------------------------------------------------------------ 1. hôm nay
TODAY = [
    Shot("intro", 1, 120, "today", "chim Lạc bay cạnh máy", "chiều muộn trên sông Sài Gòn, không một bóng người",
         "mở phim", [place(.8, "SÀI GÒN, HÔM NAY", spot="bottom left")], fade_in=1.5),
    Shot("intro", 121, 206, "today", "chim Lạc bay cạnh máy", "bóng chim trên mặt cầu: có thứ đang bay cùng ta", "cùng hướng bay"),
    Shot("intro", 327, 216, "today", "chim Lạc", "chim hiện ra trong tòa nhà gương", "bóng → hình phản chiếu"),
    Shot("intro", 543, 192, "today", "chim Lạc bay cạnh máy", "con đường không người, lá rơi, nắng xiên", "cùng hướng bay",
         [say(1.2, "Người Sài Gòn gọi tên ông mỗi ngày,/để chỉ đường.")]),
    Shot("intro", 735, 300, "today", "người đứng dưới chân tượng", "tượng hiện từ dáng đen tới mặt; bàn tay chỉ xuống sông",
         "hết đường → người đứng cuối đường",
         [say(5.6, "Ít ai hỏi ông đang chỉ cái gì."), card(8.7, "CON NƯỚC/BẠCH ĐẰNG", 3.75, "Title", f"{HERO}/{SERIES}")]),  # tựa phim nằm ngay đầu ngón tay ông
    Shot("earth", 1, 276, "today", "thứ bàn tay chỉ tới", "trọn dáng nước ta, rồi mới tới chỗ ông chỉ: một khúc sông phía bắc, cách hơn nghìn cây số", "tay chỉ xuống → rơi xuống",
         [mark(.3, "Sài Gòn", "sai_gon", 4.4), mark(3.1, "sông Bạch Đằng", "bach_dang", 4.6), mark(.9, "Hoàng Sa", "hoang_sa", 3.4, small=True), mark(.9, "Trường Sa", "truong_sa", 3.4, small=True)]),
]

# ------------------------------------------------------------------ 2. đêm, nước cạn
NIGHT = [
    Shot("stake_driving-mallet", 16, 44, "tide", "người đóng cọc", "gỗ giáng xuống đầu cọc, trong lửa đuốc; người giữ cọc nhắm mắt", "rơi xuống → giáng xuống"),
    Shot("stake_driving-back", 48, 96, "tide", "người đóng cọc", "cả một rừng đuốc: hàng trăm người cùng làm việc này", "đầu cọc → người vung vồ",
         [place(.5, "1288", "sông Bạch Đằng, những đêm trước trận đánh", 4.0, "top right")]),
    Shot("stake_field-among", 1, 132, "tide", "một người đi giữa bãi", "cọc dày, vót nhọn, đóng ngay lòng sông cạn", "lưng người → chỗ người ấy bước vào"),
    Shot("stake_driving-foot", 70, 60, "tide", "người đóng cọc", "từ sát mặt bùn nhìn lên: hai người, một cây cọc, lún thêm một nhát", "cả bãi cọc → một cây cọc"),
    Shot("tide_rising-bare", 1, 108, "tide", "người đứng trên bờ bãi", "nước đang cạn tới đáy, cọc trơ hết", "một cọc → cả bãi"),
    Shot("general_waiting-back", 1, 120, "tide", "Trần Hưng Đạo, từ sau lưng", "có một người đứng nhìn tất cả, không nói", "bãi cọc → người nhìn bãi cọc"),
    Shot("general_waiting-hands", 60, 60, "tide", "Trần Hưng Đạo", "tay đặt trên chuôi gươm, không siết", "lưng → tay"),
    Shot("general_waiting-face", 84, 108, "tide", "Trần Hưng Đạo", "ông không nhìn cọc, ông nhìn mép nước", "tay → mặt, nửa trong tối"),
]

# ------------------------------------------------------------------ 3. 1251
DEATHBED = [
    Shot("father_room-candle", 1, 84, "life", "người con", "một ngọn nến, một căn phòng im", "ngọn đuốc soi mặt → ngọn nến",
         [place(.6, "1251", "ba mươi bảy năm trước", 3.6)]),
    Shot("father_room-son_back", 1, 132, "life", "người con, từ sau vai", "người cha đang hấp hối nắm tay con", "nến → người quỳ bên nến",
         [say(.5, "Cha ông là anh ruột nhà vua,/và hận vua cho tới lúc chết.")]),
    Shot("father_hands-hands", 1, 84, "life", "người con", "tay cha siết lấy tay con", "người → tay"),
    Shot("father_son-father", 1, 144, "life", "người con nhìn cha", "điều cha đòi: lấy ngôi vua", "tay → miệng nói",
         [quote(.3, "“Con không vì cha lấy được thiên hạ,/thì cha chết dưới đất cũng không nhắm mắt.”", TOAN_THU_6)]),
    Shot("father_son-son", 96, 120, "life", "người con", "người con không trả lời", "lời nói → người nghe"),
]

# ------------------------------------------------------------------ 4. nước lên
COVERED = [
    Shot("tide_rising-half", 1, 84, "tide", "người đứng trên bờ bãi", "nước đã lên nửa thân cọc", "nuốt lời → nước dâng"),
    Shot("father_hands-hands", 108, 60, "life", "người con", "bàn tay cha lỏng ra", "nước dâng → tay buông"),
    Shot("tide_rising-covered", 1, 168, "tide", "người đứng trên bờ bãi", "không còn thấy gì nữa: mặt nước phẳng lặng", "tay buông → mặt nước khép",
         [say(.8, "Ông để lời ấy trong lòng,/nhưng không cho là phải.")]),
]

# ------------------------------------------------------------------ 5. chờ, và những lần người ta nhìn ông
WAITING = [
    Shot("dawn_ambush-boat", 1, 132, "tide", "người chèo thuyền nấp dưới rừng đước", "họ đang nấp, đang đợi", "mặt nước → người trên mặt nước"),
    Shot("dawn_ambush", 40, 84, "tide", "người trên thuyền bên cạnh", "cả đoàn thuyền giấu trong sương", "một thuyền → nhiều thuyền"),
    Shot("parade-ranks", 1, 108, "life", "một người lính trong hàng", "có lúc ông đứng trên cao, trước cả đạo quân", "lưng người chờ → lưng người lính",
         [place(.5, "1284", "duyệt binh ở Đông Bộ Đầu", 3.6, "bottom left")]),
    Shot("parade-general", 112, 72, "life", "người lính ngước nhìn", "gươm giơ lên ngược nắng", "nhìn lên → người được nhìn"),
    Shot("tattooed_ranks-tattoo", 30, 48, "life", "đồng đội đứng cạnh", "hai chữ Sát Thát trên cánh tay", "gươm giơ → tay giơ"),
    Shot("tattooed_ranks-row", 84, 60, "life", "đồng đội đứng cạnh", "cả hàng cùng thét", "một tay → cả hàng"),
    Shot("fleet_at_sea-low", 1, 108, "tide", "dân chài thấp dưới mặt sóng", "thứ họ phải chống: buồm kín chân trời", "tiếng thét → cái họ thét vào"),
    Shot("dawn_ambush-boat", 121, 60, "tide", "người chèo", "vẫn đợi", "ồn → lặng"),
    Shot("royal_boat-watch", 1, 144, "life", "nhà vua trẻ, sau vai", "người giữ binh quyền là con của kẻ hận vua", "ngồi thuyền đợi → ngồi thuyền trốn",
         [place(.4, "1285", "hai vua lánh giặc", 3.0, dark=True), say(1.6, "Lúc này binh quyền cả nước/nằm trong tay ông.")]),
    Shot("royal_boat-glance", 20, 84, "life", "nhà vua", "vua liếc cây gậy bịt sắt", "vật bị nhìn → người nhìn",
         [say(.2, "Ai cũng liếc nhìn cây gậy bịt sắt.")]),
    Shot("iron_tip-hands", 58, 66, "life", "Trần Quốc Tuấn", "ông rút mũi sắt ra, ném đi", "ánh nhìn → vật bị nhìn"),
    Shot("iron_tip-face", 124, 60, "life", "Trần Quốc Tuấn", "chỉ còn cây gậy không, mặt nhẹ đi", "tay → mặt"),
    Shot("under_hull-sinking_tip", 1, 72, "life", "mũi sắt", "nó chìm xuống nước đục", "ném đi → chìm"),
    Shot("under_hull", 1, 60, "tide", "thứ nằm dưới nước", "dưới nước là cọc", "mũi sắt → mũi cọc"),
    Shot("decoy-look_back", 1, 120, "tide", "người lính ở lái thuyền nhử", "giương cung vào sương trắng; sương tan, buồm giặc hiện ra từng chiếc; anh buông tên", "dưới nước → trên mặt nước"),
    Shot("decoy-stern", 60, 72, "tide", "người chèo thuyền nhử", "chèo chạy, về phía mặt trời", "kẻ đuổi → người chạy"),
    Shot("pursuit-chase", 1, 96, "tide", "sát nước, sau lái tàu giặc", "cả đoàn tàu lao theo", "người chạy → kẻ đuổi"),
    Shot("under_hull-gliding", 1, 84, "tide", "thứ nằm dưới nước", "sống tàu lướt sát trên đầu cọc mà không chạm, rồi lòng tàu trùm kín máy", "trên mặt nước → dưới nước"),
]

# ------------------------------------------------------------------ 6. câu hỏi bên lửa, nước quay đầu
QUESTION = [
    Shot("campfire-back", 1, 120, "life", "sau vai Trần Quốc Tuấn", "ông hỏi hai người thân tín nhất", "bóng tối của lòng tàu → đêm, bên đống lửa",
         [say(.6, "Có lần, ông đem lời cha ra/hỏi hai người gia nô.")]),
    Shot("campfire-servant", 60, 132, "life", "Trần Quốc Tuấn nhìn Yết Kiêu", "người đầy tớ khuyên đừng", "người hỏi → người trả lời",
         [quote(.3, "“Làm kế ấy tuy được phú quý một thời,/mà để lại tiếng xấu ngàn năm.”", TOAN_THU_6)]),
    Shot("tide_rising-turning", 1, 72, "tide", "sát mặt nước", "nước đứng, rồi quay đầu", "câu trả lời → con nước đổi chiều"),
    Shot("campfire-general", 150, 132, "life", "Yết Kiêu nhìn Trần Quốc Tuấn", "ông đã chọn xong từ lâu, giờ mới có người nói ra", "nước → mắt"),
    Shot("tide_rising-breaking", 1, 72, "tide", "sát mặt nước", "đầu cọc đầu tiên nhú lên", "mắt → mũi cọc"),
]

# ------------------------------------------------------------------ 7. cao trào
CLIMAX = [
    Shot("under_hull", 107, 21, "tide", "dưới thân tàu", "thân tàu sà xuống đúng đầu cọc", "nhú lên → sắp chạm"),
    Shot("ship_hold", 6, 41, "tide", "sau lưng một thủy thủ trong khoang tối", "khoang tàu yên một nhịp, rồi cọc xuyên qua ván đáy, nước ùa vào", "sắp chạm → yên bên trong → vỡ"),
    Shot("ship_strikes", 66, 54, "tide", "người trên thuyền nấp", "con tàu khựng lại", "trong khoang → trên mặt nước"),
    Shot("tide_rising-emptied", 1, 72, "tide", "người đứng trên bờ bãi", "nước rút hẳn, cọc lại trơ ra: đúng chỗ đứng đêm ấy", "tàu khựng → nước bỏ đi"),
    Shot("general_order-arm", 70, 48, "tide", "người lính cạnh Hưng Đạo Vương", "tay gươm chỉ thẳng", "nước cạn → lệnh"),
    Shot("general_order-back", 96, 60, "tide", "sau vai Hưng Đạo Vương", "ông chỉ đoàn tàu mắc cạn", "tay chỉ → thứ được chỉ"),
    Shot("ambush_closes-oars", 1, 54, "tide", "người chèo", "thuyền lao ra", "lệnh → mái chèo"),
    Shot("ambush_closes-blade", 40, 36, "tide", "sát mạn thuyền", "mái chèo bổ xuống", "lưng → mái chèo"),
    Shot("arrow_storm-archers", 1, 48, "tide", "người ở thuyền bên cạnh", "cả thuyền lao tới, tên bay qua đầu", "bổ xuống → bắn lên"),
    Shot("hull_on_stakes-gripped", 30, 44, "tide", "người ở sát thân tàu", "thân tàu nghiêng, cọc ghì lấy ván", "tên bay tới → chỗ tên rơi"),
    Shot("father_hands-hands", 30, 10, "life", "ông nhớ", "tay cha", "cọc giữ tàu → tay giữ tay", flash=True),
    Shot("ambush_closes", 90, 42, "tide", "người chèo", "áp sát", "tay → mũi thuyền"),
    Shot("iron_tip-hands", 104, 10, "life", "ông nhớ", "mũi sắt rời tay", "áp sát → buông ra", flash=True),
    Shot("arrow_storm", 90, 40, "tide", "người trên thuyền", "tàu chìm trong mưa tên", "rơi → rơi"),
    Shot("campfire-general", 200, 12, "life", "ông nhớ", "đôi mắt bên lửa", "lửa → lửa", flash=True),
    Shot("general_order-still", 104, 64, "tide", "người lính cạnh Hưng Đạo Vương", "ông đứng yên giữa tất cả", "mắt lúc ấy → mắt lúc này"),
    Shot("battle_wide-quiet", 1, 216, "tide", "người đứng trên xác tàu", "lặng: cả một dòng sông bị giữ lại", "ngắn → dài, ồn → lặng"),
    Shot("red_river-back", 1, 132, "tide", "sau lưng Hưng Đạo Vương", "cái giá của con nước ấy", "nhìn rộng → người đứng nhìn",
         [quote(1.8, "“Nước sông vì thế đỏ hết.”", TOAN_THU_5)]),
]

# ------------------------------------------------------------------ 8. ngựa đá và 1300
AFTER = [
    Shot("stone_horses-hooves", 1, 120, "life", "người đến lăng", "chân ngựa đá dính bùn", "nước đỏ → bùn trên đá",
         [say(.3, "Tù binh được dâng ở lăng/của chính vị vua mà cha ông hận.")]),
    Shot("stone_horses-rows", 1, 120, "life", "người đi dọc hàng ngựa đá", "như thể vị vua ấy cũng ra trận", "một chân → cả hàng",
         [say(.4, "Người ta thấy chân ngựa đá trước lăng/đều lấm bùn.")]),
    Shot("last_counsel-king_back", 1, 120, "life", "nhà vua, từ sau vai", "giờ ông là người nằm đó; người quỳ là vua", "lăng vua → giường ông",
         [place(.5, "1300", seconds=2.6, spot="top right")]),
    Shot("last_counsel-face", 70, 144, "life", "nhà vua nhìn ông", "lời trối của ông: không phải cho ông, cho dân", "người nghe → người nói",
         [quote(.2, "“Khoan thư sức dân, làm kế sâu rễ bền gốc,/đó là thượng sách giữ nước.”", TOAN_THU_6)]),
    Shot("last_counsel-hands", 190, 84, "life", "nhà vua", "bàn tay mở, không nắm tay ai", "miệng nói → tay"),
    Shot("last_counsel-candle", 1, 132, "life", "người còn lại", "ngọn nến lụi rồi tắt, một sợi khói", "tay → nến",
         [say(.4, "Lời cha, ông giữ gần năm mươi năm.")]),
]

# ------------------------------------------------------------------ 9. hôm nay
ENDING = [
    Shot("ending", 1, 144, "today", "người đứng dưới chân tượng", "bàn tay ấy, giờ ta biết nó chỉ gì", "tay mở → tay chỉ",
         [say(.5, "Và chưa một lần làm theo.")]),
    Shot("ending", 145, 192, "today", "theo hướng tay chỉ", "nước đang chảy; con chim ra khỏi gương, dang cánh giữa mặt trời", "tay chỉ → thứ được chỉ", fade_out=2.0),
    Shot("black", 1, 336, "today", "người xem", "nguồn sử liệu và phần dựng thêm", "hết phim", [
        card(.8, "CON NƯỚC BẠCH ĐẰNG", 4.6, note=f"{HERO}  ·  {SERIES}"),
        card(6.0, "{\\b1}Tư liệu{\\b0}/Đại Việt sử ký toàn thư, Bản kỷ q.5–6  ·  Nguyên sử q.166  ·  Lê Thị Liên và cộng sự, 2011"
                  "/Bãi cọc Yên Giang, Đồng Vạn Muối, Đồng Má Ngựa (Quảng Ninh)  ·  Bản dịch câu trích: dự án"
                  "/Ảnh vệ tinh: Sentinel-2 cloudless 2016 của EOX (CC BY 4.0), NASA Blue Marble và VIIRS  ·  Độ cao: Terrain Tiles"
                  "/Mặt bằng phố, sông © những người đóng góp OpenStreetMap  ·  Trời, vật liệu, cây: Poly Haven  ·  Nhân vật: MakeHuman, MPFB (CC0)"
                  "/Tượng ở công trường Mê Linh: Phạm Thông, 1967"
                  "/Gương mặt, trang phục, thuyền chèo, đêm đóng cọc, trong khoang tàu và cảnh bên lửa là phục dựng nghệ thuật", 7.6, "Cred")],
         fade_out=1.0),
]

SECTIONS = [("Hôm nay", TODAY), ("Đêm, nước cạn", NIGHT), ("Lời trối, 1251", DEATHBED), ("Nước lên", COVERED), ("Chờ, và những lần người ta nhìn ông", WAITING),
            ("Câu hỏi bên lửa, nước quay đầu", QUESTION), ("Cao trào", CLIMAX), ("Sau trận", AFTER), ("Trở về hôm nay", ENDING)]
SHOTS = [s for _, part in SECTIONS for s in part]

if __name__ == "__main__":
    _, total = timeline(SHOTS)
    print(len(SHOTS), "cú máy,", round(total / FPS, 1), "giây")
    for name, spans in needed(SHOTS).items():
        print(f"  {name:28s}", ", ".join(f"{a}-{b}" for a, b in spans))
