#!/bin/bash
# Khung thử một góc máy của phần lịch sử: scripts/preview.sh <cảnh>[-<góc máy>] <khung,khung> [pct] [tham số thêm]
# Ví dụ: scripts/preview.sh general_order-back 100,150 60 spp=32   -> render/stills/<cảnh>-<góc>_<khung>.jpg
source "$(dirname "$0")/blender.sh"
shot=$1 frames=$2 pct=${3:-60}
shift 3 2>/dev/null || shift $#
camera=()
[[ $shot == *-* ]] && camera=("cam=${shot#*-}")
log="$EP/render/log/$shot.txt"
run_blender "$EP/scenes/history/history_shot.py" "$log" "scene=${shot%%-*}" "${camera[@]}" "fr=$frames" "pct=$pct" spp=24 "$@"
show_log "$log" "^FRAME|^light|^RAM ready"
