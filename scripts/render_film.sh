#!/bin/bash
# Dựng bản cuối cả phim, hình 1280×536, khoảng 17 giờ, rồi ghép thành render/EP1_final.mp4.
# Thứ tự: đoạn mở đầu và đoạn kết trước để xem được sớm, rồi Trái Đất, rồi phần lịch sử.
# Ngắt lúc nào cũng được; chạy lại lệnh này thì làm tiếp từ khung còn thiếu. Xem còn bao nhiêu: python ep01_tran_hung_dao/tools/render_shots.py --plan
source "$(dirname "$0")/blender.sh"
export PYTHONIOENCODING=utf-8
cd "$EP" || exit 1
now() { date "+%d/%m %H:%M"; }
echo "$(now) bắt đầu"
python tools/render_shots.py intro && echo "$(now) xong đoạn mở đầu"
python tools/render_shots.py ending && echo "$(now) xong đoạn kết"
bash "$ROOT/scripts/render_earth.sh" && echo "$(now) xong cảnh Trái Đất"
python tools/render_shots.py && echo "$(now) xong phần lịch sử"
python edit.py final && echo "$(now) đã ghép phim"
