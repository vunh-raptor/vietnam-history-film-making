# Công trường Mê Linh 3D: nguồn, số đo, phần ước lượng

> Các bản xem thử nhắc bên dưới (`MOOD_*.mp4`, `MELINH_*.mp4`) và mã của những bản trước đã dọn khỏi dự án. Lệnh hiện hành xem `README.md` ở thư mục gốc.

Hệ toạ độ: mét, x đông, y bắc, gốc 10.77546, 106.70665. Chạy `scripts/preview_city.sh shot=A` (link 1), `shot=B` (link 2), `shot=top`, `shot=fly`, `shot=p:<6 số cuối id ảnh>`.
So với ảnh thật: `ep01_tran_hung_dao/tools/cmp.sh A` → `render/stills/cmp_A.jpg`.

| Phần | Căn cứ | Mức tin cậy |
|---|---|---|
| Bồn cây, hồ bán nguyệt, vị trí 66 cây và 51 đèn, đường bao nhà | OpenStreetMap | Đo thật; dời (+1,5; +2,5) m cho khớp ảnh. Đảo phân luồng phía bắc sửa theo ảnh 2023 |
| Vạch đường, bó vỉa Tôn Đức Thắng | 183 ảnh 360° chiếu xuống mặt đất, lấy trung vị để xoá xe | Đo từ ảnh |
| Bệ tượng | Giao 9 ảnh Mapillary (`tools/statue_landmarks.py`, sai lệch ~4 px): tam giác gần đều, cạnh 5,5–5,7 m, cao ~11 m | Đo từ ảnh |
| Tượng: vị trí, hướng, tư thế | Cùng phép đo: cao ~6,8 m kể cả chóp mũ; ngực hướng phương vị ~65°, tay chỉ ~100° | Đo từ ảnh. Bóng trùng 87,7% (IoU trung bình 9 hướng, `tools/statue_score.py`) |
| Tượng: mặt, mũ trùm, đai, kiếm, giáp đùi | 2 ảnh Commons (c17515645, c5238529) + 4 ảnh người dùng gửi (`data/melinh/user/`); 3 ảnh đã giải vị trí máy (`tools/statue_cameras_user.py` rồi `tools/statue_camera_drone.py`), nét nếp áo phía trước chiếu từ ảnh lên bề mặt | Theo ảnh, nặn bằng mắt. Nếp áo sau lưng: ảnh xa, gần đúng |
| Phù điêu chân bệ | Chỉ đúng vị trí, chưa có hình khắc | Thiếu tư liệu nét |
| Vietcombank Tower, Hilton, Mê Linh Point, Renaissance, IBC | Mặt tiền nắn phẳng từ ảnh 360°: số tầng, băng kính, cao độ | Mặt nhìn ra quảng trường: đo từ ảnh. Mặt khuất: suy đoán |
| Times Square, Bitexco, các nhà xa | Vị trí/chiều cao OSM hoặc toạ độ, hướng nhìn | Khối đơn giản |

Ảnh gốc chụp 2014–2026; mốc chính là loạt GoPro ngày 1/6/2023. Biển quảng cáo (Hyosung, Khải Hoàn Land) theo ảnh thời kỳ đó.

## Ghi nguồn
- © OpenStreetMap contributors (ODbL).
- Ảnh Mapillary (CC BY-SA 4.0): người chụp từng ảnh trong `data/melinh/sources.json`. Ảnh Wikimedia Commons: `data/melinh/commons/sources.json`.
- Ảnh chỉ dùng để đo và đối chiếu, không dán lên mô hình.
- Ảnh trong `data/melinh/user/`: một ảnh có dấu báo Phụ Nữ TP.HCM, ba ảnh chưa rõ tác giả. Chỉ dùng đo và đối chiếu, KHÔNG đưa vào phim khi chưa xin phép.
- Ảnh chụp từ trên cao phía sau (3E632cdc…) là nguồn cho lưng khăn, vạt xếp hông, tà sau, đá dưới chân phải. Chưa đạt: nét mặt, giáp vai, chòm râu xoắn, nếp áo còn gợn.
- Khuôn mặt: 22 mốc giao hội 3D từ c17515645 + 2 ảnh người dùng (`tools/fit_face.py`), vành mũ (`tools/fit_hood.py`); lưới đầu MPFB kéo theo mốc, nét mí/ria/râu đặt theo pixel ảnh. Thứ tự chạy: statue_user → statue_drone → face_fit → hood_fit. Thử nhanh: `scripts/build_statue_face.sh`, so ở `render/stills/cmp_face.jpg`.
- Mũ và tấm vải che gáy: dựng lại theo `tools/fit_cap.py` (vành, chỏm; 4 ảnh cận) + đường viền đầu trên 6 ảnh Mapillary hai bên/sau lưng (trong `statue_sdf.py`). Thứ tự chạy: … → hood_fit → cap_fit. So sánh: `cmp_face.jpg`, `cmp_side.png`.
- Tấm vải che gáy có chóp thứ ba ở phía sau, giao hội từ 4 ảnh (lệch 1–3 cm) tại (0,65; 0,50; 5,35) m trong hệ trục tượng.
- Ba ảnh hai bên do người dùng gửi (24-12-2026): `data/melinh/user/s1..s3.png`. Máy ảnh: `tools/statue_cameras_side.py` (chạy sau `statue_drone`), bóng tượng s2/s3: `tools/mask_sides.py` → `sm_s2/s3.npy`, dùng trong `carve()` của `statue_sdf.py`. So sánh: `tools/view_sides.py` (Blender) + `compare_sides_outline.py`. Chóp mũ giao hội lại từ 6 ảnh.
- Vân đồng: `tools/photo_relief.py` lọc sáng/tối của ảnh c1, n3, s2, n4 → `rl_*.npy`; `relief()` trong `statue_sdf.py` đổi thành độ lồi lõm 5–14 mm (suy đoán theo sáng tối, không phải số đo). Không dán ảnh lên mô hình. Bệ: granit nâu, tấm 1,47 × 0,76 m đo trên ảnh s3.

## Vòng khăn cổ + mũ nhìn từ sau (2026-12-24, 19:00)
- Khăn cổ có khối riêng `KV` (z 4,15–5,35 m, ô `kh`=6,5 mm), trộn vào thân ở rìa. Nếp vẽ theo pixel ảnh n3, n4, s2, s3 bằng `RG` (gờ), `GR` (rãnh), `slab` (đắp một lớp vải trong đa giác).
- Mũ sau: phiến tai, vòng xoắn, dải vải sau tai theo ảnh n4. Dải vải dưới xoắn trái theo ảnh s2.
- So ảnh cận: `blender -b --python tools/view_neck.py`, rồi `python tools/compare_neck.py` -> `render/stills/cmp_neck.jpg`.
- `models/statue.blend` dựng sáng 25-12-2026, sau lần sửa script cuối (24-12), nên theo ngày giờ file thì đã gồm ba chỉnh cuối: gờ mày nhẹ hơn, gọt lại vành mũ, giấu đường nối ngang ngực. Cách dựng lại hiện hành: xem mục hai bàn tay (2026-12-29) ở cuối trang.
- `shot=fly` không ghi đè khung cũ: phải dời `render/frames/melinh_fly` trước khi render lại.

## Mặt tiền các tòa nhà (2026-12-25)
- `scenes/city/facades.py` (nạp từ `me_linh_square.py`): cửa sổ lõm thật, kính chia theo từng tấm (1 ô UV = 1 tấm), đá ốp có khe. Số đo tường: `python tools/print_walls.py`.
- Căn cứ: ảnh nắn phẳng `data/melinh/facade/`, Commons c54381800, c57999524, c57881279/90/98, c59237683, c59145606, ảnh n3 (Hilton). Mặt khuất: suy đoán.
- Mê Linh Point: đỉnh là vành tròn phẳng gắn chữ, KHÔNG phải vòm (ảnh nắn phẳng làm trông như vòm).
- Nhà phía sau: 357 nhà theo đường bao OSM bán kính 750 m (`data/melinh/osm2/buildings.json`). Chỉ khoảng 1/3 có số tầng/chiều cao; còn lại chiều cao ĐOÁN theo diện tích. Kiểu mặt tiền của chúng là mẫu chung, không theo ảnh.
- `models/statue.blend`: bản 25-12 10:36, đã có đủ 3 chỉnh ghi là "chưa dựng" ở mục trên.

## Mở rộng bán kính ~1 km, cầu Ba Son, đường Tôn Đức Thắng (2026-12-25, tối)
- `scenes/city/city_blocks.py` (đất, đường, sông, cầu, nhà) và `scenes/city/planting.py` (cây, cỏ, đèn, ánh sáng, mù) nạp từ `me_linh_square.py`. Kết xuất chuyển từ EEVEE sang Cycles GPU.
- Thứ tự dữ liệu: `tools/city_prep.py` (Python hệ thống, cần `shapely`) → `data/melinh/city.json`; `scenes/city/trees.py` → `models/trees.blend`.
- Góc xem: `scripts/preview_city.sh shot=bridge,deck,tdt,ramp,river,aerial,city` (nhiều góc một lần); so ảnh 360°: `shot=t:t09:285:22:95`.

| Phần | Căn cứ | Mức tin cậy |
|---|---|---|
| Lòng đường, làn, vạch sang đường, bờ sông, bến | OSM; bề rộng suy từ số làn | Vị trí đúng; bề rộng gần đúng; vết mòn, miếng vá, nắp cống đặt ngẫu nhiên |
| Cầu Ba Son: tim cầu, vị trí và dáng tháp, dây | OSM + ảnh Commons `data/melinh/bason/` + ảnh 360° b00–b09 | Dáng tháp, độ nghiêng đo từ ảnh. Cao tháp 113 m, 6 làn: số liệu nhớ, CHƯA có nguồn dẫn |
| Cao độ mặt cầu, nhánh lên/xuống, vị trí trụ | Cao độ máy ảnh Mapillary | Gần đúng (~1 m); vị trí từng trụ dưới cầu dẫn là ước |
| Dãy nhà Tôn Đức Thắng | Đường bao OSM, ảnh 360° t05–t19 | Màu, kiểu mặt nhìn ra đường theo ảnh; số ô cửa gần đúng. Nhiều chiều cao là ước (vd 1151169399, 165887836, Lim Tower, CJ Tower); đỉnh Marina IFC và Lim Tower đơn giản hoá |
| Nhà còn lại | 868 đường bao OSM, chỉ 308 có chiều cao/số tầng | Chiều cao còn lại ĐOÁN; mặt tiền là mẫu chung |
| Cây | Vị trí OSM + cây rải theo mép đường; 4 cây lớn đặt theo ảnh | Loài và cỡ từng cây là suy đoán |
| Ngoài 1 km, Landmark 81 | Khối rải ngẫu nhiên; Landmark 81 đúng vị trí, dáng đơn giản | Chỉ làm chân trời |

- Chưa có: xe, người, dây điện, biển báo, chữ biển hiệu cửa hàng.
- Nguồn ảnh: `data/melinh/bason/sources.json`, người chụp ảnh 360° trong `data/melinh/corr_sel.json`. Vân mặt đường/đá/bê tông: Poly Haven (CC0).

## Lớp "tự nhiên" (thử nghiệm, 2026-12-25)
- `scenes/city/daylight.py`, bật bằng `nat=1` (tắt = bản cũ). Nắng/trời theo ảnh t07–t10 (16-4-2024, nắng sáng từ phía đông; phương vị 83°, cao 36° suy từ hướng bóng và giờ chụp). Vết nước, bụi, AO, vát cạnh, kính phồng từng tấm, nhựa đường bóng không đều, lá/cỏ loang màu, lá rụng, khe bó vỉa.
- Chi tiết gần máy chỉ rải quanh `natc=x,y` (mặc định 62,262), bán kính `natr=120` m.
- Ven sông Tôn Đức Thắng (y 114–303) sửa theo ảnh: bó vỉa | cỏ + cây non | lối đi đá xám | lan can; bỏ vạch trắng mép đường.
- So sánh: `scripts/preview_city.sh shot=t:t09:5:7:95 alt=2 spp=128 tag=_nat nat=1`, rồi `cd tools; python compare_daylight.py t09:5:7:95` → `render/stills/cmp_nat.jpg` (ảnh thật | trước | sau). Hậu kỳ (loé sáng, tối góc, hạt phim): `finish()` trong `tools/compare_daylight.py`.
- Sửa đợt 2: `tools/city_riverbank.py` → `city_nat.json` kéo bờ sông y 118–498 về cách bó vỉa 4,2 m (đo trên t07, t09, giả định máy ảnh cao ~2,1 m; sai số cỡ 0,5–1 m; OSM vẽ 10–13 m). Lotte: khối giữa + hai vai thấp theo t09–t11 (độ cao hai vai ước bằng mắt). Bụi thưa, huỳnh liên, cỏ theo cụm tròn, đá lát + dải dẫn hướng, 3 biển chỉ làn (nội dung biển đơn giản hoá thành mũi tên). Vị trí từng bụi cây là ngẫu nhiên.

## Dãy nhà Tôn Đức Thắng dựng lại theo số đo (2026-12-25, đợt 3)
Mã: `scenes/city/ton_duc_thang_buildings.py` (ghi đè kiểu nhà cũ trong `city_blocks.py`). Đo: `tools/ton_duc_thang_rectify.py` nắn phẳng 82 mặt nhà từ 74 ảnh 360° (Mapillary, CC BY-SA 4.0; id ảnh và tác giả ở `data/melinh/tdt/index.json`: bemaps1, bemaps2_hn, bemaps3_sg, phoenix_mapping_front). So ảnh: `tools/ton_duc_thang_compare.py`. Số đo giả định máy ảnh cao 2 m, sai số có thể vài phần trăm; đường bao lấy từ OSM.

| Tòa | Đo từ ảnh | Ước lượng / đoán |
|---|---|---|
| The Landmark | đỉnh khung 57 m (OSM chỉ ghi 18 tầng), tầng ~3,2 m, nhịp cột, lô gia, dải vàng hồi nam | mặt tây, mặt bắc |
| Eximbank | mặt đông trắng, vòm đỉnh, biển xanh | cao 50 m (ước), mặt sau |
| Saigon Riverside Office | vai 40 m, thân tháp ~62 m, tum ~66 m, giật cấp | mặt bắc, tây; khối thấp phía trước cao ~15 m |
| Lotte | 12 cột × 12 hàng cửa sổ, vai 47 m, đỉnh 69 m, bệ 17 m | mặt sau |
| RFC, Nexus | kính xanh, cặp nẹp đứng | RFC lấy 108 m theo ảnh (OSM 97,5); Nexus 137 m theo OSM |
| Riverbank / Le Méridien | mặt kính cong, đỉnh vòng cung, hộp trắng giữa thân | vị trí hộp ±vài m |
| Waterfront | tầng đôi ~7 m, hốc tối ốp vàng | cách xếp tấm vàng; đỉnh 117 m theo ảnh (OSM 112) |
| Lim Tower, CJ Tower | băng tầng, mặt nghiêng trên đỉnh, logo, cánh vàng | chiều cao 127 m và 81 m |
| The Kross | dáng, nẹp, băng tối giữa thân: ảnh công bố ở maisonoffice.vn, vir.com.vn | chưa có trong ảnh 4/2024. Đo ngang gần như không có; cao 137 m theo OSM; CBRE ghi hoàn thành 2026 |
| Saigon Marina IFC | dáng: ảnh công bố ở maisonoffice.vn, tuoitre.vn; 240 m, 55 tầng | cao độ khối vườn 150–192 m, độ xoay sàn, bệ 5 tầng: nhìn ảnh mà ước |
| Khối lam trắng, nhà vàng 4 tầng | cao 21 m và ~19,4 m, hàng cửa | hàng rào sơn màu chỉ lấy màu, không chép tranh |

Ảnh trong `data/melinh/web/` có bản quyền: chỉ xem để dựng, không đưa vào phim. Grand Marina / Golden River: xem mục ba dãy nhà quanh cầu Ba Son (2026-12-28).

## Lớp không khí "rừng thu, giờ vàng" (thử nghiệm, 2026-12-27)
- `scenes/city/autumn.py`, bật bằng `mo=1` (cần `nat=1`; tắt = bản cũ), mỗi lần chạy một góc. Hậu kỳ: `tools/mood_grade.py <vào> <ra>`.
- Không đổi hình khối, vị trí, vật liệu nhà/tượng/cầu. HƯ CẤU: lá ngả màu thu (TP.HCM không có), lá rụng/lá bay, cây làm khung sát ống kính, màu trời.
- Hướng nắng nằm trong khoảng xích vĩ có thật tại TP.HCM. `az=auto` (thêm `am=1` cho buổi sáng) dò hướng lọt qua khe nhà.
- Lệnh của 3 ảnh `render/stills/MOOD_*.jpg` (~3,5 phút/ảnh), chung `mo=1 nat=1 spp=128`:
  - `shot=mo1 natc=-10,-12 natr=60 az=274 el=22`
  - `shot=mo2 natc=50,200 az=70 el=14 fogd=.0013 exp=1.15`
  - `shot=mo3 natc=62,262 az=70 el=14 fogd=.00025 exp=.55 nfly=15`
- Sương (`fogd`) trên ~.002 là mất chi tiết mặt tiền.
- `anim=1` bật máy tiến, lá rơi, cành đung đưa. `fill=0` tắt tấm hắt sáng chỉ chiếu tượng + bệ (ánh sáng thêm vào, không có thật). Người dùng đã chốt lá đỏ cam (2026-12-27).

## Ba dãy nhà quanh cầu Ba Son và Landmark 81 (2026-12-28)
Mã: `scenes/city/skyline.py` (chạy trong `city_blocks.py`). Mặt bằng: OSM (`city_nat.json`, `osm_far.json` do `tools/osm_far.py` tải). Chiều cao: chiếu đường bao OSM lên ảnh 360° rồi chỉnh cho trùng nóc nhà (`tools/fit_skyline.py`, `skyline_heights.py`), sai số cỡ 2–5 m. So ảnh: `tools/compare_skyline.py`; vị trí máy của ảnh Commons c117574726 giải bằng `tools/solve_camera_c117574726.py` (gần bến Bạch Đằng, ống kính ~93 mm, lệch dưới ~6 điểm ảnh trên ảnh rộng 1920).

| Nhà | Đo / thấy trên ảnh | Ước lượng / đoán |
|---|---|---|
| Opera Residence (2 tháp) | cao 103 và 98 m, dời ~5,7 m so với OSM; cột ban công lệch bậc, sàn vươn ở góc, lan can kính trên nóc | nhịp lệch bậc từng tầng là ngẫu nhiên; mặt đông |
| The Galleria | 55–56 m, đế 4 tầng khung đất nung, dải nâu vươn ở góc, cột kem, mái hiên kem | số nhịp ban công mặt dài |
| The Hallmark, The Mett, The Crest | 131, 106, 105 m; nẹp đứng, khe tối, kính hai sắc, khung xám khối đế | mặt không có ảnh; chữ THE HALLMARK đặt gần đúng chỗ |
| Vinhomes Golden River (5 tháp) | 122–172 m tới sàn mái; kính xanh sẫm, khe ban công, tầng kỹ thuật giữa thân, vây xám trên nóc | thứ tự ban công từng tầng ngẫu nhiên |
| Grand Marina | Lake 172 m theo ảnh; các tháp khác 180–188 m theo OSM | ảnh 2023–24 còn đang xây: phần nóc và mặt ngoài hoàn thiện là đoán |
| Landmark 81 | đỉnh 461,2 m (OSM); các bậc 400, 395, 384, 341, 328, 304, 299, 215 m và tầng kỹ thuật đo trên c117574726 (0,585 m/điểm ảnh) | các ống phía đông bắc xếp theo ảnh c179846185–187, độ cao ước bằng mắt |
| Central Park, Sunwah Pearl, Saigon Pearl, The Manor, Pearl Plaza | chiều cao đo trên c117574726 | một tháp OSM thiếu: vị trí theo chiều sâu sai có thể ~100 m; mặt tiền kiểu chung |
| 1.500 nhà nền còn lại | mặt bằng OSM | phần lớn không ghi số tầng: chiều cao ngẫu nhiên 3–6 tầng |
| Nhà thấp và cây xen kẽ ở Bình Thạnh, An Khánh | không đo | OSM ở đây còn thiếu nhà: `tools/binh_thanh_houses.py` rải nhà nhỏ và cây ngẫu nhiên vào ô trống (`bt_fill.json`), chỉ để khỏi trơ đất |

- Quận 1 chỉnh theo ảnh từ cầu (b02, b05): RFC/Nexus bớt xanh, Le Méridien nóc phẳng (bản trước dựng cong) và khối nhô đưa từ 32 lên 45 m. Lề bộ hành cầu Ba Son: bậc thấp 30 cm + lan can nan dẹp (ảnh b06), trước đây dựng nhầm thành tường chắn.
- Bờ Thủ Thiêm: cỏ, đất trống, dải cây sát sông theo ảnh cuối 2023 (`tools/thu_thiem_green.py`); vị trí từng cây là ngẫu nhiên. Không dựng xe bán hàng, rào công trình.
- Ảnh: Mapillary (CC BY-SA 4.0) và Commons (`data/melinh/lm81/sources.json`), chỉ dùng để đo và so sánh, không dán lên mô hình.

## Đoạn bay mở đầu và đoạn kết (2026-12-31)
Ba bản bay trước (34 giây, bản nhìn bằng mắt chim, bản cắt thành năm cú) đã bỏ. Mã hiện tại: `scenes/flight/`. Thành phố dựng sẵn một lần bằng `scripts/build_city.sh` (~10 phút) thành `models/city_base.blend`; máy quay, nắng và chim Lạc thêm vào sau, nên mỗi lần thử chỉ mất một đến vài phút.

- `flight_path.py`: đoạn mở đầu là **một cú bay liền, không cắt**, 1932 khung (80 giây, khoảng 1 km). Chủ phim chọn lại đường đi ngày 31/12: bắt đầu ở đầu cầu Ba Son bên Thủ Thiêm, nhìn hàng cây, mặt sông và Landmark 81; đi hết chiều dài cầu; rẽ trái theo nhánh N1 xuống Tôn Đức Thắng, thân máy và góc nhìn cùng quay chứ không trượt ngang; tới tòa Riverfront Financial Centre mới quay góc nhìn sang mặt kính cho thấy chim; quay lại trục đường, sà xuống Tôn Đức Thắng, lượn quanh tượng. Đoạn kết có hai cú (bàn tay tượng, mặt nước; 336 khung). Chạy riêng để xem tốc độ, độ lia, chỗ bay thấp nhất: `python scenes/flight/flight_path.py [ending]`.
- Nắng: phương vị 276,5°, là chiều 16 tháng 4 theo lịch nay, đúng ngày trận Bạch Đằng. Cả đoạn mở đầu chỉ có một mặt trời cao 19,5°, khoảng 4 giờ 40 chiều, để lúc máy lượn tới phía đông thì nắng nằm đúng sau đầu tượng; đoạn kết 14–17°. Nắng phía đông đã thử và bỏ: sáng hơn nhưng phẳng, mất bóng đổ.
- Màu: đoạn mở đầu dùng bộ `DUSK` (hồng đào, tím khói, nắng cam) của bản 28/12, chủ phim chọn lại ngày 29/12 và dặn chỉ dùng cho đoạn này; đoạn kết giữ bộ `GOLD`. Hai bộ nằm ở `flight_light.py`, lớp chấm màu ở `tools/grade.py` (`opening`, `ending`).
- Vị trí bàn tay tượng lấy từ mô hình, khớp số đo từ ảnh (`data/melinh/statue_pts.json`) trong 10 cm.
- Khung thử: `scripts/preview_flight.sh fr=60,430 [film=ending]`. Dò va chạm: thêm `check=1`.
- Lá: `scenes/city/drifting_leaves.py`, rải dọc đường dọn cảnh trong `dressing_route.py`. Tùy chọn khi dựng thành phố: `lk` số lá, `lglow` độ sáng của lá.

HƯ CẤU: lá đỏ cam, dải lá uốn lượn, vệt nắng trên sông (giảm còn 2% để không cháy trắng), kính Riverbank Place sáng hơn thật, màu trời, viền nắng tăng cường trên tượng, vệt nắng riêng lướt qua bàn tay chỉ (thật ra thân tượng che mất nắng ở chỗ này), chim Lạc bằng bụi sáng và quầng trống đồng. Dáng chim theo chim Lạc trên mặt trống Ngọc Lũ. Không đổi hình khối, vị trí của nhà, cầu, tượng.

## Hai bàn tay, cổ tay áo và thân tượng nét hơn (2026-12-29)
Chủ phim thấy ngón tay chỉ chưa nét. Có hai lý do. Tay cũ chỉ là vài khối tròn trên lưới ô 11 mm, không có khớp, móng, kẽ ngón. Chất liệu đồng cũ lại nhẵn và loang mờ, trong khi đồng thật rỗ, có gờ sắc và gỉ cam. Nay hai bàn tay tạc riêng trên lưới 3,5 mm rồi nối êm vào thân, và cả tượng dùng chất liệu đồng mới.

Thứ tự chạy: `scripts/build_statue_hands.sh` (~6 phút) → `scripts/build_statue.sh` (~8 phút) → `scripts/replace_statue.sh` (20 giây, đưa tượng mới vào `models/city_base.blend`, khỏi dựng lại cả thành phố; bản cũ còn ở `city_base_previous.blend`).

- `tools/fit_hands.py`: lấy bàn tay người mẫu MPFB (CC0), uốn từng khớp cho mốc và đường viền trùng ảnh. Tay phải khớp trên 5 ảnh (c1, n3, n1, s2, s3), viền trùng 92–94%; tay trái đang nắm kiếm khớp theo mốc trên ảnh n3 và n1, thêm vài mốc ở s2 và c1. Miệng tay áo là hình bầu dục, tìm cùng lúc với bàn tay.
- `tools/sculpt_hands.py`: tạc khối. `scenes/city/statue_parts.py`: nối khối vào thân, đo độ lồi lõm trước khi giấu mép nên hết vệt nối sáng ngang ngực.
- `scenes/city/bronze.py`: chất liệu đồng của cả tượng. Cỡ hạt và sắc màu lấy theo ảnh c17515645 (1 điểm ảnh = 0,7 mm): lớp đất miết tay chồng nhau, vết rỗ, gỉ cam ở mặt dưới, mặt trên bạc màu.
- Thử nhanh bàn tay dưới đúng máy quay và nắng của phim, 15 giây một lượt: `scripts/view_hand.sh`.
- So với ảnh thật: `render/stills/hand_right.jpg`, `hand_left.jpg` (ảnh ở trên, mô hình ở dưới).

| Phần | Căn cứ | Mức tin cậy |
|---|---|---|
| Tư thế, cỡ tay, chỗ đặt, bề dày ngón, miệng tay áo, vòng nếp thứ hai của tay áo phải | Mốc và đường viền trên ảnh | Đo từ ảnh |
| Mặt sần của da và vải | Sáng tối của ảnh c1 (tay phải, ngực, khăn), n3 (tay trái) | Suy theo sáng tối, không phải số đo |
| Kiểu vân đồng: lớp đất miết, vết rỗ, gỉ cam, chỗ bạc màu | Ảnh c1 | Kiểu và cỡ theo ảnh; vị trí từng vết là ngẫu nhiên |
| Móng tay, nếp khớp, gân mu tay, nếp vải nhỏ | Không ảnh nào đủ nét | ĐOÁN |
