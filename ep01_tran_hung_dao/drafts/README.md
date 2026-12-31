# Bản thử của tập 1 (cất ngày 31/12/2026)

Chép từ thư mục tạm để khỏi mất. Chưa ghép vào phim.

| Thư mục | Có gì | Trạng thái |
|---|---|---|
| `voice/` | `ref/c10.wav` là mẫu **giọng 2**; `clone.py` đọc câu mới theo mẫu; `hear.py`, `wordprob.py` kiểm tra câu đọc | giọng đã được chọn |
| `map/` | bộ vẽ bản đồ, hai bản đồ (`out/flight`, `out/plan`), 25 câu giọng 2 đã cắt gọn (`trim/`), đoạn mẫu 90 giây (`sample/ban_do_mau.mp4`) | chờ duyệt |
| `narration/` | `loi_ke_theo_thoi_gian.md` là lời kể mới, sinh ra từ `lines.py` bằng `write_doc.py` | chờ duyệt |
| `ctx/` | ba hình bối cảnh `mau_*.png` | chờ duyệt |

Git chỉ thấy tệp `.py` và `.md`. Tiếng, hình, phim và `.json` bị `.gitignore` bỏ qua, nên chỉ có trên máy này.

## Lệnh (chạy trong `map/`)

    python mapfilm.py flight out/flight        # vẽ lại một bản đồ; bản kia là plan
    python ../voice/clone.py jobs.json         # đọc câu bằng giọng 2 (môi trường có voxcpm); câu đã có thì bỏ qua

Lời của mẫu giọng 2 (`clone.py` cần đúng lời này) nằm ở biến `REF` cuối `map/lines.py`. Chạy `lines.py` sẽ ghi đè `jobs.json`.

`sample_mix.py` cần `voice/mixcache/` (379 MB, không chép): tạo thư mục ấy rồi chạy `voice/cache_bed.py`.
