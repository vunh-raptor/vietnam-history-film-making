"""Lời mẫu quanh bản đồ. key -> (lời đọc, chữ trên hình: "/" xuống dòng, "|" tách phụ đề). Giọng 2."""
L = {
 # A. chiến dịch 1287-88
 "A1": ("Cuối năm một nghìn hai trăm tám mươi bảy, giặc Nguyên Mông kéo sang đánh nước ta lần thứ ba.", "Cuối năm 1287, giặc Nguyên Mông/kéo sang đánh nước ta lần thứ ba."),
 "A2": ("Quân bộ tràn qua ải phía Bắc. Quân thủy men theo bờ biển, rồi ngược sông đi vào.", "Quân bộ tràn qua ải phía Bắc.|Quân thủy men theo bờ biển,/rồi ngược sông đi vào."),
 "A3": ("Hai cánh quân gặp nhau ở Vạn Kiếp.", "Hai cánh quân gặp nhau ở Vạn Kiếp."),
 "A4": ("Đoàn thuyền chở lương thì đi sau cùng. Tướng ta là Trần Khánh Dư đón đánh ở Vân Đồn. Lương thực mất sạch.", "Đoàn thuyền chở lương thì đi sau cùng.|Tướng ta là Trần Khánh Dư đón đánh/ở Vân Đồn. Lương thực mất sạch."),
 "A5": ("Trong làng, dân đã giấu hết thóc.", "Trong làng, dân đã giấu hết thóc."),
 "A6": ("Không còn gì ăn, giặc phải rút về. Cánh quân thủy, do tướng Ô Mã Nhi dẫn đầu, tìm đường ra biển.", "Không còn gì ăn, giặc phải rút về.|Cánh quân thủy, do tướng Ô Mã Nhi dẫn đầu,/tìm đường ra biển."),
 "A7": ("Đường ấy đi qua sông Bạch Đằng. Và ông đã chờ sẵn ở đó.", "Đường ấy đi qua sông Bạch Đằng.|Và ông đã chờ sẵn ở đó."),
 # B. thế trận
 "B0": ("Nước lớn thì cọc ngập kín. Nước rút, cọc lại nhô lên.", "Nước lớn thì cọc ngập kín.|Nước rút, cọc lại nhô lên."),
 "B1": ("Kế của ông là thế này.", "Kế của ông là thế này."),
 "B2": ("Giặc muốn ra biển thì phải xuôi theo dòng sông này.", "Giặc muốn ra biển/thì phải xuôi theo dòng sông này."),
 "B3": ("Ông cho cắm cọc, chắn ngang các cửa sông.", "Ông cho cắm cọc, chắn ngang các cửa sông."),
 "B4": ("Quân ta nấp kín trong rừng, hai bên bờ.", "Quân ta nấp kín trong rừng, hai bên bờ."),
 "B5": ("Đợi nước lớn, một toán thuyền nhỏ ra khiêu chiến, rồi giả thua, nhử giặc đuổi vào bãi cọc.", "Đợi nước lớn, một toán thuyền nhỏ/ra khiêu chiến,|rồi giả thua, nhử giặc đuổi vào bãi cọc."),
 "B6": ("Nước vừa rút, thuyền giặc mắc cạn. Quân ta hai bên cùng đổ ra.", "Nước vừa rút, thuyền giặc mắc cạn.|Quân ta hai bên cùng đổ ra."),
 "B7": ("Khó nhất là chờ cho đúng lúc. Đánh sớm, nước còn cao, giặc chạy thoát. Đánh muộn, cọc nhô lên, giặc quay đầu.", "Khó nhất là chờ cho đúng lúc.|Đánh sớm, nước còn cao, giặc chạy thoát.|Đánh muộn, cọc nhô lên, giặc quay đầu."),
 "B8": ("Trong lòng ông cũng giấu một điều, kín hơn cả bãi cọc, đã ba mươi bảy năm.", "Trong lòng ông cũng giấu một điều,/kín hơn cả bãi cọc, đã ba mươi bảy năm."),
 # C. 1285
 "C1": ("Nghĩa là giết giặc Mông Cổ. Đạo quân ấy vừa nuốt trọn nước Tống.", "Nghĩa là giết giặc Mông Cổ.|Đạo quân ấy vừa nuốt trọn nước Tống."),
 "C2": ("Đầu năm một nghìn hai trăm tám mươi lăm, chúng tràn xuống nước ta. Kinh thành Thăng Long rơi vào tay giặc.", "Đầu năm 1285, chúng tràn xuống nước ta.|Kinh thành Thăng Long rơi vào tay giặc."),
 "C3": ("Thế giặc mạnh quá. Thượng hoàng, là cha của vua, hỏi thử Trần Hưng Đạo: hay là ta đầu hàng?", "Thế giặc mạnh quá.|Thượng hoàng, là cha của vua,/hỏi thử Trần Hưng Đạo: hay là ta đầu hàng?"),
 "C4": ("Ông đáp: Xin chém đầu thần trước, rồi hãy hàng.", "Ông đáp:/“Xin chém đầu thần trước, rồi hãy hàng.”"),
 "C5": ("Hai cha con nhà vua phải trốn trên một chiếc thuyền nhỏ. Còn thuyền rồng của vua thì cho chạy hướng khác, để lừa giặc.", "Hai cha con nhà vua phải trốn/trên một chiếc thuyền nhỏ.|Còn thuyền rồng của vua thì cho chạy/hướng khác, để lừa giặc."),
 "C6": ("Đi theo bảo vệ là Trần Hưng Đạo. Quân cả nước ở trong tay ông.", "Đi theo bảo vệ là Trần Hưng Đạo.|Quân cả nước ở trong tay ông."),
 "C7": ("Mà cha của ông từng thù nhà vua.", "Mà cha của ông từng thù nhà vua."),
 "C8": ("Ai cũng liếc cây gậy bịt sắt trong tay ông, sợ ông trả thù.", "Ai cũng liếc cây gậy bịt sắt trong tay ông,/sợ ông trả thù."),
 "C9": ("Ông hiểu. Từ đó, ông chỉ chống cây gậy không.", "Ông hiểu. Từ đó, ông chỉ chống cây gậy không."),
}
if __name__ == "__main__":
    import json, os, sys
    H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); V = os.path.dirname(H) + "/voice"
    REF = "Người Sài Gòn gọi tên ông mỗi ngày, để chỉ đường. Ít ai hỏi ông đang chỉ cái gì. Khoan thư sức dân, làm kế sâu rễ bền gốc, đó là thượng sách giữ nước."
    order = [k for k in L if k[0] in "BC"] + [k for k in L if k[0] == "A"]
    jobs = [dict(ref=f"{V}/ref/c10.wav", ref_text=REF, text=L[k][0], how="", seed=s, out=f"{H}/voice/{k}_t{s}.wav", mode="full") for s in (1, 2) for k in order]
    json.dump(jobs, open(H + "/jobs.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    json.dump({k: v[0] for k, v in L.items()}, open(H + "/want.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(len(jobs), "lượt đọc;", sum(len(v[0].split()) for v in L.values()), "tiếng")
