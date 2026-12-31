#!/bin/bash
# Xem nhanh bàn tay chỉ của tượng dưới nắng của phim, khỏi mở cả thành phố: scripts/view_hand.sh [fr=110,144] [film=ending] [spp=48] [out=view_hand]
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/view_hand.txt"
run_blender "$EP/tools/view_hand.py" "$log" "$@"
show_log "$log" "STILL|hand"
