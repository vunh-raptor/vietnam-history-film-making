#!/bin/bash
# Xem thử một nhân vật trong ánh đèn studio -> render/stills/char_<out>.jpg
# scripts/preview_character.sh who=thd frame=face|half|full expression=resolve:1 [spp=64] [out=tên]
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/character.txt"
run_blender "$EP/scenes/history/preview_character.py" "$log" "$@"
show_log "$log" "^face marks"
