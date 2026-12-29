#!/bin/bash
# Đoạn bay trong thành phố, từ cảnh dựng sẵn models/city_base.blend.
# scripts/preview_flight.sh fr=1,150 [film=ending] [pct=100] [spp=24] [check=1]   khung thử -> render/stills/{intro,ending}_####.jpg
# scripts/preview_flight.sh all=1 [film=ending] [span=1-120]                      cả đoạn  -> render/frames/{intro,ending}
# Xem chuyển động cỡ nhỏ: thêm out=motion/intro (hoặc motion/ending) pct=60 spp=6 every=2 blur=0
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/flight.txt"
run_blender "$EP/scenes/flight/flight_shot.py" "$log" "$@"
show_log "$log" "STILL|PASS|TOO CLOSE|CAMERA|no glass" "${LINES_SHOWN:-14}"
