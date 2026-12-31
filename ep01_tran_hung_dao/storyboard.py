"""Bảng dựng tập 1: "Con nước Bạch Đằng". Chỗ duy nhất quyết định thứ tự, độ dài, lời kể và chữ trên hình.

Kể theo thứ tự thời gian: mỗi đoạn mở bằng năm, nơi, người và lý do, kết bằng việc xảy ra tiếp theo.
Câu hỏi trong phút đầu: bức tượng đang chỉ cái gì? Hình cuối trả lời: con nước.

Mạch: today (hôm nay) · map (bản đồ, gia phả) · life (một đời, 1251 tới 1300) · tide (bãi cọc và trận đánh năm 1288).

Nguồn khung: "<cảnh>-<góc máy>" theo scenes/history/camera_setups.py; chỉ "<cảnh>" là góc mặc định trong scenes/history/stage_*.py;
"map-<tên>" là bản đồ vẽ bằng scenes/map/mapfilm.py. Giờ của câu kể lấy theo độ dài tiếng thật
(render/sound/lengths.json, do sound/lengths.py đo); chưa đọc thì ước theo nhịp. Bản đồ dài ngắn theo lời, các cảnh Blender giữ nguyên số khung.
Kiểm: python ../.claude/skills/nolan-epic-style/scripts/check_edit.py storyboard.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "lib"))
from shotlist import MEASURED, FPS, Shot, as_spoken, card, end_of_lines, mark, needed, place, sentences, settle, spoken, tell, timeline, use_lengths  # noqa: E402,F401

use_lengths(os.path.join(HERE, "render", "sound", "lengths.json"))

TOAN_THU_5 = "Đại Việt sử ký toàn thư, Bản kỷ q.5"
TOAN_THU_6 = "Đại Việt sử ký toàn thư, Bản kỷ q.6"
NGUYEN_SU_209 = "Nguyên sử q.209"
HERO = "Trần Hưng Đạo"
SERIES = "Những con đường mang tên người  ·  Tập 1"


# Lời của ba bản đồ có giờ đặt riêng trong scenes/map/cues.json
SAID = {
    "flight": {
        "C2": "Đầu năm 1285, chúng tràn xuống nước ta. Kinh thành Thăng Long rơi vào tay giặc.",
        "C3": "Thế giặc mạnh quá. Thượng hoàng, là cha của vua, hỏi thử Trần Hưng Đạo: hay là ta đầu hàng?",
        "C4": ("Ông đáp: “Xin chém đầu thần trước, rồi hãy hàng.”", TOAN_THU_6),
        "C5": "Hai cha con nhà vua phải trốn trên một chiếc thuyền nhỏ. Còn thuyền rồng của vua thì cho chạy hướng khác, để lừa giặc.",
    },
    "campaign": {
        "A1": "Cuối năm 1287, giặc Nguyên Mông kéo sang đánh nước ta lần thứ ba.",
        "A2": "Quân bộ tràn qua ải phía Bắc. Quân thủy men theo bờ biển, rồi ngược sông đi vào.",
        "A3": "Hai cánh quân gặp nhau ở Vạn Kiếp.",
        "A4": "Đoàn thuyền chở lương thì đi sau cùng. Tướng ta là Trần Khánh Dư đón đánh ở Vân Đồn. Lương thực mất sạch.",
        "A5": "Trong làng, dân đã giấu hết thóc.",
        "A6": "Không còn gì ăn, giặc phải rút về. Cánh quân thủy, do tướng Ô Mã Nhi dẫn đầu, tìm đường ra biển.",
        "A7": "Đường ấy đi qua sông Bạch Đằng. Và ông đã chờ sẵn ở đó.",
    },
    "plan": {
        "B1": "Kế của ông là thế này.",
        "B2": "Giặc muốn ra biển thì phải xuôi theo dòng sông này.",
        "B3": "Ông cho cắm cọc, chắn ngang các cửa sông.",
        "B4": "Quân ta nấp kín trong rừng, hai bên bờ.",
        "B5": "Đợi nước lớn, một toán thuyền nhỏ ra khiêu chiến, rồi giả thua, nhử giặc đuổi vào bãi cọc.",
        "B6": "Nước vừa rút, thuyền giặc mắc cạn. Quân ta hai bên cùng đổ ra.",
    },
}


def retime(cue, said):
    """Kéo giãn giờ của một bản đồ theo tiếng thật, giữ nguyên khoảng nghỉ giữa các câu. Chưa đo tiếng thì giờ không đổi."""
    old, new, S, E = [0.], [0.], cue["S"], cue["E"]
    for key, sentence in said.items():
        text = as_spoken(sentence[0] if isinstance(sentence, tuple) else sentence)
        start = new[-1] + S[key] - old[-1]
        old += [S[key], E[key]]
        new += [start, start + MEASURED.get(text, E[key] - S[key])]

    def moved(t):
        i = next((i for i in range(1, len(old)) if t <= old[i]), 0)
        if not i:
            return new[-1] + t - old[-1]
        return new[i - 1] + (t - old[i - 1]) * (new[i] - new[i - 1]) / (old[i] - old[i - 1])

    return {"seconds": moved(cue["seconds"]), "S": {k: moved(t) for k, t in S.items()}, "E": {k: moved(t) for k, t in E.items()}}


with open(os.path.join(HERE, "scenes", "map", "cues.json"), encoding="utf8") as f:
    CUES = {name: retime(cue, SAID[name]) for name, cue in json.load(f).items()}  # {bản đồ: {seconds, S: giây bắt đầu từng câu, E: giây kết thúc}}


def told(scene):
    """Các câu của một bản đồ, đặt đúng giờ mà bản đồ đang vẽ theo."""
    cue = CUES[scene]
    return [line for key, sentence in SAID[scene].items() for line in tell(cue["S"][key], sentence, seconds=cue["E"][key] - cue["S"][key])]


def map_shot(name, tail, eyes, learns, join, lines, before=()):
    """Bản đồ dài đúng bằng lời của nó, cộng `tail` giây. before: (lời, số giây) của cú trước còn đọc tràn sang."""
    end = end_of_lines(before[0]) - before[1] if before else end_of_lines(lines)
    return Shot(f"map-{name}", 1, round((end + tail) * FPS), "map", eyes, learns, join, lines)


# ------------------------------------------------------------------ 1. Sài Gòn hôm nay
TODAY = [
    Shot("intro", 1, 1932, "today", "chim Lạc bay cạnh máy, tới cuối là người đứng dưới chân tượng", "chiều muộn Sài Gòn không một bóng người; có con chim lạ bay cùng ta, chỉ thấy trong gương; cuối đường là một bàn tay chỉ xuống sông", "mở phim",
         [place(2.9, "SÀI GÒN, HÔM NAY", spot="bottom right"),
          *tell(4.0,
              "Sài Gòn có rất nhiều con đường mang tên người.",
              "Ngày nào ta cũng đi trên những cái tên ấy, mà ít khi hỏi họ đã sống ra sao."),
          *tell(13.2,
              "Chiều nay, ta ghé thăm một người trong số đó. Qua cầu Ba Son, rẽ trái, rồi cứ xuôi theo bờ sông."),
          *tell(20.6,
              "Dưới cầu, nước sông vẫn lên, vẫn xuống mỗi ngày."),
          *tell(27.0,
              "Tên ông được đặt cho một con đường dài hơn năm cây số, từ chợ Bến Thành vào tới Chợ Lớn."),
          *tell(41.2,
              "Con chim trong kính kia là con chim trên mặt trống đồng, hơn hai nghìn năm tuổi.",
              "Chuyện sắp kể đây, hẳn nó đã từng bay qua."),
          *tell(52.2,
              "Người Sài Gòn gọi tên ông mỗi ngày, để chỉ đường: Trần Hưng Đạo.",
              "Tên thật của ông là Trần Quốc Tuấn. Hưng Đạo Vương là tước vua phong."),
          *tell(64.6,
              "Tượng ông đứng bên sông này từ năm 1967, một tay chỉ xuống nước.",
              "Đi ngang cả nghìn lần, ít ai hỏi: ông đang chỉ cái gì?"),
          card(76.5, "CON NƯỚC/BẠCH ĐẰNG", 3.9, "Title", f"{HERO}/{SERIES}")], fade_in=1.5),
]

# ------------------------------------------------------------------ 2. Bối cảnh: hơn bảy trăm năm trước
BACKGROUND = [
    Shot("earth", 1, 108, "today", "thứ bàn tay chỉ tới", "trọn dáng nước ta, rồi mới tới chỗ ông chỉ: một khúc sông phía bắc, cách hơn nghìn cây số", "tay chỉ xuống → rơi xuống",
         [mark(.3, "Sài Gòn", "sai_gon", 4.0), mark(.9, "Hoàng Sa", "hoang_sa", 3.4, small=True), mark(.9, "Trường Sa", "truong_sa", 3.4, small=True)]),
    map_shot("world", 1.587, "người xem", "đế quốc Mông Cổ lớn tới đâu, Đại Việt nằm ở đâu", "trọn dáng nước ta → cả lục địa phía trên nó",
         [place(8.0, "Thế kỷ 13", "đế quốc Mông Cổ", 4.0, "top left"), *tell(0.5,
              "Bến sông trước mặt ông mang tên Bạch Đằng, một con sông ở ngoài Bắc, cách đây hơn nghìn cây số.",
              "Muốn biết ông đã làm gì trên con sông ấy, phải lùi lại hơn bảy trăm năm.",
              "Ngày ấy, nước ta tên là Đại Việt, do nhà Trần trị vì. Kinh đô là Thăng Long, nay là Hà Nội.",
              "Ở phương Bắc, quân Mông Cổ đang nuốt hết nước này tới nước khác. Phía tây, họ đánh sang tận Đông Âu. Phía đông, họ bắt nước Cao Ly thần phục.",
              "Rồi họ chiếm nước Đại Lý, ở Vân Nam, sát ngay trên đầu nước ta.",
              "Họ đòi vua Trần quy phục. Vua Trần không chịu.",
              "Thế là trong ba mươi năm, họ đem quân sang đánh ba lần.",
              "Cả ba lần, Trần Hưng Đạo đều cầm quân. Nhưng chuyện của ông bắt đầu sớm hơn, từ trong chính nhà mình.")]),
]

# ------------------------------------------------------------------ 3. Năm 1251: lời trối của người cha
FATHER = [place(0.4, "1251", "Trần Liễu, cha của Trần Hưng Đạo, hấp hối", 4.0, "top left"), *tell(0.6,
    "Năm 1251. Người đang hấp hối là Trần Liễu, cha của ông.",
    "Trần Liễu là anh ruột của nhà vua, Trần Thái Tông.",
    "Mười bốn năm trước, nhà vua chưa có con nối dõi, còn vợ Trần Liễu thì đang mang thai. Triều đình đưa bà sang làm hoàng hậu của nhà vua.",
    "Trần Liễu nổi loạn, nhưng yếu thế, phải xin hàng. Vua tha cho anh, mà mối hận thì còn.")]
DEATHBED = [
    Shot("father_room-candle", 1, 84, "life", "người con", "một ngọn nến, một căn phòng im", "bản đồ thế giới → một ngọn nến trong một căn phòng",
         FATHER),
    map_shot("family", .293, "người xem", "ai là anh, ai là em, và bà hoàng hậu từng là vợ ai", "ngọn nến → gia phả của nhà ấy",
             [], before=(FATHER, 84 / FPS)),
    Shot("father_room-son_back", 1, 132, "life", "người con, từ sau vai", "người cha đang hấp hối nắm tay con", "cái tên trên gia phả → người đang nằm đó",
         tell(0.4,
              "Giờ sắp chết, Trần Liễu nắm tay con trai mà trối:")),
    Shot("father_hands-hands", 1, 84, "life", "người con", "tay cha siết lấy tay con", "người → tay"),
    Shot("father_son-father", 1, 144, "life", "người con nhìn cha", "điều cha đòi: lấy ngôi vua", "tay → miệng nói",
         [*tell(0.2,
              ("“Con không vì cha lấy được thiên hạ, thì cha chết dưới đất cũng không nhắm mắt.”", TOAN_THU_6))]),
    Shot("father_son-son", 96, 120, "life", "người con", "người con không trả lời", "lời nói → người nghe",
         tell(2.4,
              "Nghĩa là: con hãy cướp lấy ngôi vua.",
              "Sử chép: Trần Hưng Đạo để lời ấy trong lòng, nhưng không cho là phải.")),
]

# ------------------------------------------------------------------ 4. Năm 1258: giặc sang lần thứ nhất
FIRST_WAR = [
    map_shot("war1258", 1.144, "người xem", "đường quân Mông Cổ theo sông Hồng, rồi bị đánh bật ở Đông Bộ Đầu", "người con im lặng → cả nước có giặc",
         [place(0.4, "1258", "giặc sang lần thứ nhất", 4.0, "top left"), *tell(4.8,
              "Năm 1258, quân Mông Cổ sang lần thứ nhất. Trần Hưng Đạo khi ấy được giao giữ biên giới.",
              "Chúng từ Vân Nam theo sông Hồng kéo xuống, vào được Thăng Long.",
              "Nhưng chỉ ít ngày sau, quân ta đánh bật chúng ra, ngay ở bến Đông Bộ Đầu, bên kinh thành.")]),
]

# ------------------------------------------------------------------ 5. Năm 1279: lời đe của nhà Nguyên
THREAT = [
    map_shot("pretext", 1.26, "người xem", "đường đi Chiêm Thành xuyên qua giữa nước ta", "thắng rồi → họ lại tới, bằng giấy tờ",
         [place(0.4, "1279", "nước Tống mất", 4.0, "top left"), *tell(0.9,
              "Hơn hai mươi năm sau, Mông Cổ, nay đã xưng là nhà Nguyên, diệt xong nước Tống.",
              "Họ lại bắt vua ta sang chầu. Vua ta thoái thác, không đi. Họ gửi chiếu dọa: không sang được, thì nộp vàng thay cho thân mình.",
              ("“Bằng không, hãy sửa sang thành trì mà đợi.”", NGUYEN_SU_209),
              "Rồi họ hỏi mượn đường đi đánh Chiêm Thành, ở phía Nam.",
              "Đường ấy xuyên qua giữa nước ta. Mượn đường chỉ là cái cớ để đánh Đại Việt.")]),
]

# ------------------------------------------------------------------ 6. Năm 1284: cả nước chuẩn bị
PREPARE = [
    Shot("parade-ranks", 1, 108, "life", "một người lính trong hàng", "có lúc ông đứng trên cao, trước cả đạo quân", "cái cớ → cả nước chuẩn bị",
         [place(0.5, "1284", "duyệt binh ở Đông Bộ Đầu", 3.6, "bottom left"), *tell(0.4,
              "Vua trao quân cả nước cho Trần Hưng Đạo. Ông duyệt binh ở Đông Bộ Đầu, đúng nơi từng thắng giặc.",
              "Quân sĩ tự thích lên tay hai chữ Sát Thát, nghĩa là giết giặc Mông Cổ.",
              "Triều đình mời bô lão cả nước về điện Diên Hồng hỏi kế. Muôn người cùng đáp: đánh!", gap=.45)]),
    Shot("parade-general", 112, 72, "life", "người lính ngước nhìn", "gươm giơ lên ngược nắng", "nhìn lên → người được nhìn"),
    Shot("tattooed_ranks-tattoo", 30, 48, "life", "đồng đội đứng cạnh", "hai chữ Sát Thát trên cánh tay", "gươm giơ → tay giơ"),
    Shot("tattooed_ranks-row", 84, 60, "life", "đồng đội đứng cạnh", "cả hàng cùng thét", "một tay → cả hàng"),
    Shot("fleet_at_sea-low", 1, 108, "tide", "dân chài thấp dưới mặt sóng", "thứ họ phải chống: buồm kín chân trời", "tiếng thét → cái họ thét vào"),
]

# ------------------------------------------------------------------ 7. Đầu năm 1285: giặc sang lần thứ hai
SECOND_WAR = [
    Shot("map-flight", 1, round(CUES["flight"]["seconds"] * FPS), "map", "người xem", "mất kinh thành, thuyền nhỏ chở hai vua, thuyền rồng đi hướng khác", "buồm giặc kín biển → đường chúng vào nước ta",
         told("flight")),
]

# ------------------------------------------------------------------ 8. Trên chiếc thuyền nhỏ
SMALL_BOAT = [
    Shot("royal_boat-watch", 1, 144, "life", "nhà vua trẻ, sau vai", "người giữ binh quyền là con của kẻ hận vua", "chiếc thuyền trên bản đồ → người ngồi trong thuyền",
         [place(0.4, "1285", "hai vua lánh giặc", 3.0, "top left", dark=True), *tell(0.4,
              "Đi theo bảo vệ là Trần Hưng Đạo. Quân cả nước ở trong tay ông.",
              "Mà cha của ông từng thù nhà vua.",
              "Ai cũng liếc cây gậy bịt sắt trong tay ông, sợ ông trả thù.", gap=.45)]),
    Shot("royal_boat-glance", 20, 84, "life", "nhà vua", "vua liếc cây gậy bịt sắt", "vật bị nhìn → người nhìn"),
    Shot("iron_tip-hands", 58, 66, "life", "Trần Quốc Tuấn", "ông rút mũi sắt ra, ném đi", "ánh nhìn → vật bị nhìn"),
    Shot("iron_tip-face", 124, 60, "life", "Trần Quốc Tuấn", "chỉ còn cây gậy không, mặt nhẹ đi", "tay → mặt",
         tell(0.2,
              "Ông hiểu. Từ đó, ông chỉ chống cây gậy không.")),
    Shot("under_hull-sinking_tip", 1, 72, "life", "mũi sắt", "nó chìm xuống nước đục", "ném đi → chìm"),
]

# ------------------------------------------------------------------ 9. Bên lửa: ông trả lời cha
QUESTION = [
    Shot("campfire-back", 1, 120, "life", "sau vai Trần Quốc Tuấn", "ông hỏi hai người thân tín nhất", "mũi sắt chìm vào tối → đêm, bên đống lửa",
         tell(0.2,
              "Giữa những ngày nước loạn ấy, ông đem lời trối của cha ra hỏi hai gia nô, Yết Kiêu và Dã Tượng. Hai người can:")),
    Shot("campfire-servant", 60, 132, "life", "Trần Quốc Tuấn nhìn Yết Kiêu", "người đầy tớ khuyên đừng", "người hỏi → người trả lời",
         tell(3.0,
              ("“Làm kế ấy tuy được phú quý một thời, mà để lại tiếng xấu ngàn năm.”", TOAN_THU_6))),
    Shot("campfire-general", 150, 132, "life", "Yết Kiêu nhìn Trần Quốc Tuấn", "ông đã chọn xong từ lâu, giờ mới có người nói ra", "người khuyên → người nghe",
         tell(2.7,
              "Ông nghe mà khóc, rồi khen hai người.")),
]

# ------------------------------------------------------------------ 10. Mùa hè năm 1285: giặc thua
COUNTER = [
    map_shot("summer1285", 1.235, "người xem", "quân ta lấy lại Thăng Long, Ô Mã Nhi chạy thoát ra biển", "ông đã chọn → ông đánh",
         [place(0.4, "mùa hè 1285", "quân ta phản công", 4.0, "top left"), *tell(0.9,
              "Tới mùa hè, giặc đã mỏi mệt. Quân ta phản công, lấy lại Thăng Long.",
              "Tướng giặc là Ô Mã Nhi chỉ còn một chiếc thuyền, chạy thoát ra biển. Hơn hai năm sau, hắn quay lại.")]),
]

# ------------------------------------------------------------------ 11. Cuối năm 1287: giặc sang lần thứ ba
THIRD_WAR = [
    Shot("map-campaign", 1, round(CUES["campaign"]["seconds"] * FPS), "map", "người xem", "hai cánh quân, đoàn thuyền lương bị đánh, đường rút qua sông Bạch Đằng", "kẻ chạy thoát → kẻ quay lại",
         [place(0.4, "1287", "giặc sang lần thứ ba", 4.0, "top left"), *told("campaign")]),
    Shot("earth", 109, 168, "map", "người xem", "từ trên cao hạ xuống đúng khúc sông ấy", "điểm sáng trên bản đồ → dòng sông thật",
         [mark(.3, "sông Bạch Đằng", "bach_dang", 3.0), *tell(0.3,
              "Ba trăm năm mươi năm trước, cũng trên sông này, Ngô Quyền từng đóng cọc dưới nước mà phá quân Nam Hán.")]),
]

# ------------------------------------------------------------------ 12. Đêm, bãi cọc, năm 1288
NIGHT = [
    Shot("stake_driving-mallet", 16, 44, "tide", "người đóng cọc", "gỗ giáng xuống đầu cọc, trong lửa đuốc; người giữ cọc nhắm mắt", "rơi xuống → giáng xuống",
         tell(0.3,
              "Nay Trần Hưng Đạo dùng lại kế ấy. Quân ta đóng cọc xuống lòng sông, vào lúc nước cạn nhất.",
              "Cọc bằng gỗ lim, gỗ táu, dài gần ba mét.",
              "Cọc đóng xong, ông cho phủ cỏ lên trên.")),
    Shot("stake_driving-back", 48, 96, "tide", "người đóng cọc", "cả một rừng đuốc: hàng trăm người cùng làm việc này", "đầu cọc → người vung vồ",
         [place(0.5, "1288", "sông Bạch Đằng, những đêm trước trận đánh", 4.0, "top right")]),
    Shot("stake_field-among", 1, 132, "tide", "một người đi giữa bãi", "cọc dày, vót nhọn, đóng ngay lòng sông cạn", "lưng người → chỗ người ấy bước vào"),
    Shot("stake_driving-foot", 70, 60, "tide", "người đóng cọc", "từ sát mặt bùn nhìn lên: hai người, một cây cọc, lún thêm một nhát", "cả bãi cọc → một cây cọc"),
    Shot("tide_rising-bare", 1, 108, "tide", "người đứng trên bờ bãi", "nước đang cạn tới đáy, cọc trơ hết", "một cọc → cả bãi",
         tell(0.45,
              "Nước lớn thì cọc ngập kín. Nước rút, cọc lại nhô lên.")),
]

# ------------------------------------------------------------------ 13. Kế đánh
PLAN = [
    Shot("map-plan", 1, round(CUES["plan"]["seconds"] * FPS), "map", "người xem", "cọc ở đâu, quân nấp ở đâu, nhử giặc đi đường nào, vì sao phải canh con nước", "bãi cọc thật → bãi cọc trên bản đồ",
         told("plan")),
]

# ------------------------------------------------------------------ 14. Ông đứng chờ con nước
WAITING = [
    Shot("general_waiting-back", 1, 120, "tide", "Trần Hưng Đạo, từ sau lưng", "có một người đứng nhìn tất cả, không nói", "thế trận → người bày ra nó",
         tell(0.3,
              "Khó nhất là chờ cho đúng lúc. Đánh sớm, nước còn cao, giặc chạy thoát. Đánh muộn, cọc nhô lên, giặc quay đầu.")),
    Shot("general_waiting-hands", 60, 60, "tide", "Trần Hưng Đạo", "tay đặt trên chuôi gươm, không siết", "lưng → tay"),
    Shot("general_waiting-face", 84, 108, "tide", "Trần Hưng Đạo", "ông không nhìn cọc, ông nhìn mép nước", "tay → mặt, nửa trong tối",
         tell(3.6,
              "Lời trối của cha, ông cũng giấu kín như bãi cọc dưới nước, đã ba mươi bảy năm.")),
    Shot("tide_rising-half", 1, 84, "tide", "người đứng trên bờ bãi", "nước đã lên nửa thân cọc", "mặt ông → nước dâng"),
    Shot("father_hands-hands", 108, 60, "life", "người con", "bàn tay cha lỏng ra", "nước dâng → tay buông"),
    Shot("tide_rising-covered", 1, 168, "tide", "người đứng trên bờ bãi", "không còn thấy gì nữa: mặt nước phẳng lặng", "tay buông → mặt nước khép",
         tell(1.6,
              "Nước lên, khép lại trên đầu cọc.")),
]

# ------------------------------------------------------------------ 15. Sáng mồng Tám tháng Ba
MORNING = [
    Shot("dawn_ambush-boat", 1, 132, "tide", "người chèo thuyền nấp dưới rừng đước", "họ đang nấp, đang đợi", "mặt nước → người trên mặt nước",
         [place(0.4, "8 tháng Ba, 1288", "trận Bạch Đằng", 3.6, "top left"), *tell(1.0,
              "Hai bên bờ, quân ta nấp sẵn trong rừng ngập mặn.",
              "Sáng mồng Tám tháng Ba, đoàn thuyền Ô Mã Nhi xuôi dòng xuống tới nơi. Nước đang lớn.")]),
    Shot("dawn_ambush", 40, 84, "tide", "người trên thuyền bên cạnh", "cả đoàn thuyền giấu trong sương", "một thuyền → nhiều thuyền"),
    Shot("dawn_ambush-boat", 121, 60, "tide", "người chèo", "vẫn đợi", "ồn → lặng"),
]

# ------------------------------------------------------------------ 16. Nhử giặc
DECOY = [
    Shot("under_hull", 1, 60, "tide", "thứ nằm dưới nước", "dưới nước là cọc", "người nấp → thứ nằm dưới nước"),
    Shot("decoy-look_back", 1, 120, "tide", "người lính ở lái thuyền nhử", "giương cung vào sương trắng; sương tan, buồm giặc hiện ra từng chiếc; anh buông tên", "dưới nước → trên mặt nước",
         tell(0.3,
              "Một toán thuyền nhỏ của ta ra khiêu chiến, rồi vờ thua, bỏ chạy.")),
    Shot("decoy-stern", 60, 72, "tide", "người chèo thuyền nhử", "chèo chạy, về phía mặt trời", "kẻ đuổi → người chạy"),
    Shot("pursuit-chase", 1, 96, "tide", "sát nước, sau lái tàu giặc", "cả đoàn tàu lao theo", "người chạy → kẻ đuổi",
         tell(0.3,
              "Giặc dốc cả đoàn thuyền đuổi theo.")),
    Shot("under_hull-gliding", 1, 84, "tide", "thứ nằm dưới nước", "sống tàu lướt sát trên đầu cọc mà không chạm, rồi lòng tàu trùm kín máy", "trên mặt nước → dưới nước",
         tell(0.1,
              "Nước còn cao. Thuyền lướt sát trên đầu cọc, mà chúng không hay.")),
]

# ------------------------------------------------------------------ 17. Nước rút, trận đánh
CLIMAX = [
    Shot("tide_rising-turning", 1, 72, "tide", "sát mặt nước", "nước đứng, rồi quay đầu", "lòng tàu lướt qua → con nước đổi chiều",
         tell(0.5,
              "Rồi con nước quay đầu.")),
    Shot("tide_rising-breaking", 1, 72, "tide", "sát mặt nước", "đầu cọc đầu tiên nhú lên", "nước quay đầu → đầu cọc nhú lên",
         tell(0.4,
              "Nước rút, rất gấp.")),
    Shot("under_hull", 107, 21, "tide", "dưới thân tàu", "thân tàu sà xuống đúng đầu cọc", "nhú lên → sắp chạm"),
    Shot("ship_hold", 6, 41, "tide", "sau lưng một thủy thủ trong khoang tối", "khoang tàu yên một nhịp, rồi cọc xuyên qua ván đáy, nước ùa vào", "sắp chạm → yên bên trong → vỡ"),
    Shot("ship_strikes", 66, 54, "tide", "người trên thuyền nấp", "con tàu khựng lại", "trong khoang → trên mặt nước"),
    Shot("tide_rising-emptied", 1, 72, "tide", "người đứng trên bờ bãi", "nước rút hẳn, cọc lại trơ ra: đúng chỗ đứng đêm ấy", "tàu khựng → nước bỏ đi",
         tell(0.2,
              "Cả đoàn thuyền giặc mắc lại trên bãi cọc.")),
    Shot("general_order-arm", 70, 48, "tide", "người lính cạnh Hưng Đạo Vương", "tay gươm chỉ thẳng", "nước cạn → lệnh"),
    Shot("general_order-back", 96, 60, "tide", "sau vai Hưng Đạo Vương", "ông chỉ đoàn tàu mắc cạn", "tay chỉ → thứ được chỉ"),
    Shot("ambush_closes-oars", 1, 54, "tide", "người chèo", "thuyền lao ra", "lệnh → mái chèo",
         tell(0.1,
              "Phục binh hai bên bờ đổ ra.")),
    Shot("ambush_closes-blade", 40, 36, "tide", "sát mạn thuyền", "mái chèo bổ xuống", "lưng → mái chèo"),
    Shot("arrow_storm-archers", 1, 48, "tide", "người ở thuyền bên cạnh", "cả thuyền lao tới, tên bay qua đầu", "bổ xuống → bắn lên"),
    Shot("hull_on_stakes-gripped", 30, 44, "tide", "người ở sát thân tàu", "thân tàu nghiêng, cọc ghì lấy ván", "tên bay tới → chỗ tên rơi"),
    Shot("father_hands-hands", 30, 10, "life", "ông nhớ", "tay cha", "cọc giữ tàu → tay giữ tay", flash=True),
    Shot("ambush_closes", 90, 42, "tide", "người chèo", "áp sát", "tay → mũi thuyền"),
    Shot("iron_tip-hands", 104, 10, "life", "ông nhớ", "mũi sắt rời tay", "áp sát → buông ra", flash=True),
    Shot("arrow_storm", 90, 40, "tide", "người trên thuyền", "tàu chìm trong mưa tên", "rơi → rơi"),
    Shot("campfire-general", 200, 12, "life", "ông nhớ", "đôi mắt bên lửa", "lửa → lửa", flash=True),
    Shot("general_order-still", 104, 64, "tide", "người lính cạnh Hưng Đạo Vương", "ông đứng yên giữa tất cả", "mắt lúc ấy → mắt lúc này"),
]

# ------------------------------------------------------------------ 18. Tan trận
AFTERMATH = [
    Shot("battle_wide-quiet", 1, 216, "tide", "người đứng trên xác tàu", "lặng: cả một dòng sông bị giữ lại", "ngắn → dài, ồn → lặng",
         tell(2.6,
              "Ngay sử nhà Nguyên cũng chép: tên bắn như mưa, đánh từ sáng sớm tới chiều tối.")),
    Shot("red_river-back", 1, 158, "tide", "sau lưng Hưng Đạo Vương", "cái giá của con nước ấy", "nhìn rộng → người đứng nhìn",
         tell(0.1,
              ("Sử ta chép: “Nước sông vì thế đỏ hết.”", TOAN_THU_5),
              "Hơn bốn trăm chiến thuyền bị bắt. Ô Mã Nhi bị bắt sống.", gap=.3), slow=1.2),
]

# ------------------------------------------------------------------ 19. Lăng vua Trần Thái Tông
TOMB = [
    Shot("stone_horses-hooves", 1, 228, "life", "người đến lăng", "chân ngựa đá dính bùn", "nước đỏ → bùn trên đá",
         [place(0.4, "1288", "lăng vua Trần Thái Tông", 3.6, "top left"), *tell(0.2,
              "Ô Mã Nhi bị giải tới lăng Trần Thái Tông, vị vua mà cha của ông từng hận.",
              "Trước đó, giặc từng đào lăng này, định phá.",
              "Giờ người ta thấy chân ngựa đá lấm bùn, như thể vua đã khuất cũng ra trận.",
              "Vua Trần Nhân Tông đề thơ:",
              ("“Xã tắc hai phen chồn ngựa đá, non sông nghìn thuở vững âu vàng.”", "Trần Nhân Tông, bản dịch Trần Trọng Kim"), gap=.4)], slow=1.9),
    Shot("stone_horses-rows", 1, 228, "life", "người đi dọc hàng ngựa đá", "như thể vị vua ấy cũng ra trận", "một chân → cả hàng", slow=1.9),
]

# ------------------------------------------------------------------ 20. Giặc thôi hẳn
PEACE = [
    map_shot("peace1294", 1.193, "người xem", "đế quốc ấy dừng lại trước nước ta", "ngựa đá đứng yên → quân giặc thôi hẳn",
         [place(0.4, "1294", "nhà Nguyên bãi binh", 4.0, "top left"), *tell(0.9,
              "Nhà Nguyên còn sửa soạn đánh lần thứ tư. Nhưng năm 1294, vua Nguyên mất, họ bãi binh.")]),
]

# ------------------------------------------------------------------ 21. Năm 1300: lời dặn của ông
COUNSEL = [
    Shot("last_counsel-king_back", 1, 120, "life", "nhà vua, từ sau vai", "giờ ông là người nằm đó; người quỳ là vua", "giặc đã thôi → ông cũng sắp đi",
         [place(0.5, "1300", "Trần Hưng Đạo ốm nặng", 3.6, "top right"), *tell(0.2,
              "Năm 1300, Trần Hưng Đạo ốm nặng. Vua tới thăm, hỏi: nếu ông mất, giặc lại sang, thì làm thế nào?")]),
    Shot("last_counsel-face", 70, 144, "life", "nhà vua nhìn ông", "lời trối của ông: không phải cho ông, cho dân", "người nghe → người nói",
         tell(3.2,
              ("“Khoan thư sức dân, làm kế sâu rễ bền gốc, đó là thượng sách giữ nước.”", TOAN_THU_6))),
    Shot("last_counsel-hands", 190, 84, "life", "nhà vua", "bàn tay mở, không nắm tay ai", "miệng nói → tay",
         tell(3.0,
              "Nghĩa là: đừng vắt kiệt sức dân. Dân có vững, nước mới vững.")),
    Shot("last_counsel-candle", 1, 132, "life", "người còn lại", "ngọn nến lụi rồi tắt, một sợi khói", "tay → nến"),
    Shot("ending", 1, 144, "today", "người đứng dưới chân tượng", "bàn tay ấy, giờ ta biết nó chỉ gì", "tay mở → tay chỉ",
         tell(0.3,
              "Lời trối của cha, ông giữ gần năm mươi năm.",
              "Và chưa một lần làm theo.")),
]

# ------------------------------------------------------------------ 22. Sài Gòn hôm nay (kết)
ENDING = [
    Shot("ending", 145, 192, "today", "theo hướng tay chỉ", "nước đang chảy; con chim ra khỏi gương, dang cánh giữa mặt trời", "tay chỉ → thứ được chỉ",
         tell(0.8,
              "Ông đang chỉ con nước.",
              "Ngày nào nó cũng lên, rồi lại xuống, ngay dưới tay ông."), fade_out=2.0),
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

SECTIONS = [
    ("Sài Gòn hôm nay", TODAY),
    ("Bối cảnh: hơn bảy trăm năm trước", BACKGROUND),
    ("Năm 1251: lời trối của người cha", DEATHBED),
    ("Năm 1258: giặc sang lần thứ nhất", FIRST_WAR),
    ("Năm 1279: lời đe của nhà Nguyên", THREAT),
    ("Năm 1284: cả nước chuẩn bị", PREPARE),
    ("Đầu năm 1285: giặc sang lần thứ hai", SECOND_WAR),
    ("Trên chiếc thuyền nhỏ", SMALL_BOAT),
    ("Bên lửa: ông trả lời cha", QUESTION),
    ("Mùa hè năm 1285: giặc thua", COUNTER),
    ("Cuối năm 1287: giặc sang lần thứ ba", THIRD_WAR),
    ("Đêm, bãi cọc, năm 1288", NIGHT),
    ("Kế đánh", PLAN),
    ("Ông đứng chờ con nước", WAITING),
    ("Sáng mồng Tám tháng Ba", MORNING),
    ("Nhử giặc", DECOY),
    ("Nước rút, trận đánh", CLIMAX),
    ("Tan trận", AFTERMATH),
    ("Lăng vua Trần Thái Tông", TOMB),
    ("Giặc thôi hẳn", PEACE),
    ("Năm 1300: lời dặn của ông", COUNSEL),
    ("Sài Gòn hôm nay (kết)", ENDING),
]
SECTIONS, LATE = settle(SECTIONS)  # LATE: [(câu, số giây)] những câu phải lùi lại vì câu trước đọc dài
SHOTS = [s for _, part in SECTIONS for s in part]


def map_cues(source):
    """{seconds, told: [(giây bắt đầu, độ dài, câu)]} của một bản đồ, tính từ đầu cú máy, kể cả câu cú trước đọc tràn sang."""
    start, shot = next((start / FPS, s) for start, s in timeline(SHOTS)[0] if s.source == source)
    return {"seconds": shot.seconds, "told": [(at - start, length, text) for at, length, text in sentences(SHOTS) if at < start + shot.seconds and at + length > start]}


if __name__ == "__main__":
    _, total = timeline(SHOTS)
    print(len(SHOTS), "cú máy,", round(total / FPS, 1), "giây")
    for name, spans in needed(SHOTS).items():
        print(f"  {name:28s}", ", ".join(f"{a}-{b}" for a, b in spans))
