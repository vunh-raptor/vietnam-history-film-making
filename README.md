# Những con đường mang tên người

Loạt phim ngắn lịch sử Việt Nam, dựng hoàn toàn bằng Python và Blender. Mỗi tập mở đầu trên một con đường của TP.HCM, rồi đi tìm con người đã cho con đường ấy cái tên.

**Tập 1: Con nước Bạch Đằng** (Trần Hưng Đạo), khoảng 9 phút rưỡi, mở đầu bằng một cú máy liền, lặng, 67 giây. Mọi cảnh đã dựng xong, âm thanh đã trộn xong.

Kho này chỉ chứa mã nguồn và tài liệu. Cảnh Blender, bản đồ, ảnh tham khảo, âm thanh và khung hình đều nằm ngoài kho; các lệnh bên dưới tải hoặc dựng lại chúng.

## Đọc trước

- [Kịch bản](ep01_tran_hung_dao/docs/02_script.md): từng cú máy, lời đọc, chữ trên hình (sinh ra từ `storyboard.py`)
- [Sử liệu](ep01_tran_hung_dao/docs/01_sources.md): nguyên văn, nguồn, mức chắc chắn
- [Hiện vật và cảnh Bạch Đằng](ep01_tran_hung_dao/docs/04_bach_dang_artifacts.md): phần nào có căn cứ, phần nào tưởng tượng
- [Khu Mê Linh 3D](ep01_tran_hung_dao/docs/03_me_linh_3d.md): số đo tượng, nhà, cầu, sông
- [Âm thanh](ep01_tran_hung_dao/docs/05_sound.md): từng đoạn nghe gì, tiếng nào có căn cứ, tiếng nào thế chỗ
- [Phong cách phim](.claude/skills/nolan-epic-style/SKILL.md): quy tắc máy quay, ánh sáng, dựng, cho cả series
- [Kế hoạch series](SERIES_PLAN.md)

## Cần có

- Blender 5.3, bật extension MPFB và cài gói `makehuman_system_assets`
- Python 3.13: `pip install --user numpy scipy opencv-python pillow shapely matplotlib` (Blender dùng chung các gói này)
- ffmpeg, Git Bash, card NVIDIA có OptiX. Máy đang dùng: RTX 3060 12 GB, RAM 16 GB
- Âm thanh chạy trong môi trường Python riêng `.venv-sound`, để không đụng các gói Blender đang dùng (lệnh cài ở đầu `scripts/sound.sh`). Giọng người kể cũng vậy, `.venv-voice` (lệnh cài ở đầu `scripts/narrator.sh`)
- Token Mapillary trong `.env` (mẫu: `.env.example`), chỉ khi cần tải lại ảnh đường phố

Mỗi lúc chỉ chạy **một** Blender: hai bản cùng lúc sẽ hết bộ nhớ. Blender nằm chỗ khác thì đặt biến `BLENDER`.

## Làm phim

Chạy bằng Git Bash, từ thư mục gốc. Một lệnh làm hết: giọng đọc, khớp giờ, bản đồ, trộn tiếng, ghép phim. Ngắt rồi chạy lại thì làm tiếp phần còn thiếu.

```bash
scripts/make_film.sh          # bản nháp, xem ngay được: render/EP1_draft.mp4
scripts/make_film.sh final    # dựng nốt mọi khung Blender (nhiều giờ), ra render/EP1_final.mp4
```

Từng bước riêng:

```bash
E=ep01_tran_hung_dao

# khung thử
scripts/preview.sh general_waiting-face 100,150 60        # một góc máy của phần lịch sử
python $E/tools/preview_shots.py                          # mọi góc trong bảng dựng còn thiếu ảnh
scripts/preview_flight.sh fr=60,430,900                   # đoạn mở đầu; thêm film=ending cho đoạn kết
scripts/preview_character.sh who=thd expression=resolve:1 # một nhân vật
scripts/view_hand.sh fr=110,144                           # riêng bàn tay tượng dưới nắng của phim, 15 giây
python $E/tools/review_sheet.py sheet.jpg stake_driving-back_0096 tide_rising-half_0042   # ghép bảng ảnh đã chấm màu
python $E/tools/film_overview.py render/review/overview.jpg --part 1/2                    # cả phim trên một trang
python $E/tools/check_cameras.py pursuit-chase            # đo nhòe, lia, nghiêng của máy quay, không dựng ảnh

# xem chuyển động cỡ nhỏ: chỗ lộ ra đèn chớp, vật giật mà ảnh tĩnh không thấy
python $E/tools/preview_motion.py tide_rising-half        # không nêu góc máy thì làm hết phần lịch sử, mất vài giờ
scripts/preview_flight.sh all=1 out=motion/intro pct=60 spp=6 every=2 blur=0   # đoạn mở đầu; đoạn kết: film=ending out=motion/ending
python $E/tools/check_motion.py                           # tự dò chỗ chớp, chỗ giật

# giọng người kể: đọc trên card đồ họa, đừng chạy lúc đang dựng hình
scripts/narrator.sh                                       # chỉ đọc những câu chưa có tiếng hoặc vừa đổi chữ
scripts/narrator.sh try ending_0001_0                     # một câu, tám lượt, để chọn lượt hay nhất

# khớp giờ và bản đồ
python $E/sound/lengths.py                                # đo tiếng đã đọc; phụ đề, bản đồ, bản trộn tự theo số này
python $E/scenes/map/mapfilm.py all                       # chín bản đồ, chỉ vẽ lại cái đã đổi

# âm thanh: chỉ dùng CPU, chạy được cả lúc đang dựng hình
scripts/sound.sh                                          # trộn cả phim (~2 phút); edit.py tự lấy bản trộn này
scripts/sound.sh climax ending                            # chỉ vài đoạn, để nghe thử
# nhạc nền: chép bản nhạc vào ep01_tran_hung_dao/sound/music/music2.m4a (không lên git), rồi chạy lại scripts/sound.sh

# cả phim
python $E/edit.py draft                                   # bản nháp, ghép từ bản xem chuyển động và khung thử
python $E/edit.py draft part1.mp4 --until 127             # chỉ ghép tới giây 127
python $E/tools/render_shots.py --plan                    # còn thiếu bao nhiêu khung
python $E/tools/render_shots.py                           # dựng bản cuối, ngắt lúc nào cũng chạy tiếp được
python $E/edit.py final                                   # ghép bản cuối 1280×720
```

Sửa thứ tự, độ dài, lời kể hay chữ trên hình thì sửa `storyboard.py`, rồi chạy `python $E/tools/write_script_doc.py` để sinh lại kịch bản.

## Dựng lại dữ liệu từ đầu

```bash
(cd assets && python fetch_polyhaven.py && python fetch_plants.py)   # trời, vật liệu, cây (CC0)
python lib/patterns.py                                               # hình xăm rồng, hoa văn giáp và vải
scripts/build_statue_hands.sh                                        # hai bàn tay tượng, khớp theo ảnh (~6 phút)
scripts/build_statue.sh                                              # tượng Trần Hưng Đạo (~8 phút)
blender -b --python $E/scenes/city/trees.py                          # cây đô thị
scripts/build_city.sh                                                # thành phố mùa thu quanh tượng (~10 phút)
scripts/replace_statue.sh                                            # chỉ khi sửa tượng sau này: thay tượng trong thành phố đã dựng
scripts/build_army.sh                                                # quân Đại Việt
(cd $E/earth && python fetch_tiles.py dem img bm osm vii:2025-04-16 && python bake_maps.py && python dream_maps.py && python star_map.py && python country_map.py)
scripts/render_earth.sh                                              # trọn dáng nước ta từ quỹ đạo, hạ xuống cửa Bạch Đằng
```

Tượng và nhà cửa được đo từ ảnh Mapillary, OpenStreetMap và ảnh tự chụp. Các script đo nằm trong `tools/`; ảnh và số đo không nằm trong kho. Bản đồ sao cần danh mục Yale Bright Star ở `earth/data/stars/bsc.json`.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `lib/` | Dùng chung cho mọi tập: `heroes` nhân vật, `armor` giáp và vải, `acting` diễn xuất, `soldiers` quân, `boats` thuyền, `people` tư thế, `striking` vung vồ và cầm dụng cụ, `core` ánh sáng và nước, `node_builder` `shadernodes` `geonodes` vật liệu, `animate` khóa hình, `shotlist` bảng dựng |
| `scripts/` | Lệnh chạy Blender |
| `ep01_tran_hung_dao/storyboard.py` | Bảng dựng: chỗ duy nhất quyết định thứ tự, độ dài, lời và chữ |
| `ep01_tran_hung_dao/edit.py` | Ghép phim: hình, màu, chữ, tiếng |
| `…/scenes/flight/` | Máy quay, nắng, chim Lạc của đoạn mở đầu và đoạn kết |
| `…/scenes/city/` | Công trường Mê Linh, tượng, đường Tôn Đức Thắng, cầu Ba Son, cây, lá |
| `…/scenes/history/` | Phần lịch sử: `history_shot` điều phối, `stage_*` dàn cảnh, `camera_setups` góc máy, `natural_look` ánh sáng |
| `…/scenes/orbit/` | Trọn dáng nước Việt Nam nhìn từ quỹ đạo, hạ liền mạch xuống bãi cọc |
| `…/scenes/map/` | Bản đồ và gia phả: `mapfilm` vẽ từng bản đồ, `mapkit` bộ vẽ, `history_maps` bảy bản đồ kể chuyện, `context` hình bối cảnh, `dreamscape` nền mơ (sông sáng, mây thật), `arrival` nối cú quỹ đạo vào bản đồ, `plates` và `sprites` dựng tấm nền, hình tàu bằng Blender, `cues.json` giờ từng câu |
| `…/earth/` | Tải và nướng bản đồ, vị trí mặt trời, mặt trăng, sao năm 1288 |
| `…/tools/` | Khung thử, chấm màu, dựng cuối; đo đạc từ ảnh và bản đồ |
| `…/sound/` | Âm thanh: `score` từng đoạn, `background` bus nhạc nền, `narrator` giọng người kể, `period_instruments` nhạc cụ, `foley` tiếng động, `moments` mốc giờ lấy từ hình, `mixer` trộn |
| `…/audio/` | Bản tiếng đầu tiên, đã bị bác, không dùng nữa |

## Quy ước đặt tên

- File, hàm, biến: tiếng Anh, `snake_case`. Tên riêng giữ nguyên, không dấu: `me_linh_square`, `ton_duc_thang_buildings`, `BAI_TU_LONG`.
- Nguồn khung hình: `<cảnh>-<góc máy>`, ví dụ `tide_rising-half`. Ảnh thử, nhật ký và khung cuối đều theo tên này.
- Chú thích và tài liệu viết tiếng Việt.

## Nguồn và giấy phép dữ liệu

Bản đồ © những người đóng góp OpenStreetMap (ODbL). Ảnh vệ tinh Sentinel-2 cloudless 2016 của EOX (CC BY 4.0), NASA Blue Marble và VIIRS. Độ cao Terrain Tiles. Ảnh đường phố Mapillary (CC BY-SA 4.0). Trời, vật liệu, cây Poly Haven (CC0). Nhân vật MakeHuman / MPFB (CC0). Tiếng: phần lớn CC0; gió, sóng, dế từ kho moodist (giấy phép Pixabay hoặc CC0); tên từng bản thu ghi ở `render/sound/credits.txt`. Giọng người kể do mô hình VoxCPM2 (Apache 2.0) tạo ra, không phải người thật. Gương mặt các nhân vật lịch sử là tưởng tượng: không có chân dung thời Trần nào còn lại.
