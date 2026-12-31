#!/bin/bash
# Dựng tượng Trần Hưng Đạo -> models/statue.blend rồi so với ảnh thật: scripts/build_statue.sh [h=.010 hh=.005 kh=.0055]
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/statue.txt"
run_blender "$EP/scenes/city/statue_sdf.py" "$log" "$@"
show_log "$log" "^[0-9]+s |nose|eye z|head box|tuong|dau" 30
cd "$EP/tools" && python statue_score.py && python compare_user_photos.py && python compare_head.py
