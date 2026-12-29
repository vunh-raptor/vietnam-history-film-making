#!/bin/bash
# Chỉ dựng nhanh đầu tượng rồi so khuôn mặt với ảnh: scripts/build_statue_face.sh [hh=.005]
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/statue_face.txt"
run_blender "$EP/scenes/city/statue_sdf.py" "$log" h=.025 hh=.005 views=face "$@"
show_log "$log" "huong mat"
python "$EP/tools/compare_face.py"
