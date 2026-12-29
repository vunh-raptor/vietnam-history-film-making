#!/bin/bash
# Xem thành phố từ một góc cố định, để so với ảnh thật: scripts/preview_city.sh shot=A [nat=1] [spp=32]
# shot: A, B (hai ảnh Mapillary mốc), t:<tag>:yaw:pitch:fov (ảnh 360 dọc tuyến), hoặc tên góc trong me_linh_square.py
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/city.txt"
run_blender "$EP/scenes/city/me_linh_square.py" "$log" "$@"
show_log "$log" "^$"
