#!/bin/bash
# Dựng kho quân Đại Việt -> models/viet_army.blend: scripts/build_army.sh [only=fighter1,stake_worker0] [sheet=1]
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/build_army.txt"
run_blender "$EP/scenes/history/bake_army.py" "$log" "$@"
show_log "$log" "^BAKED" 30
