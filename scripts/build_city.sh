#!/bin/bash
# Dựng thành phố mùa thu quanh tượng Mê Linh rồi lưu models/city_base.blend (~10 phút, cần models/statue.blend và models/trees.blend).
# scripts/build_city.sh [save=<tên file khác trong models/>]
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/build_city.txt"
run_blender "$EP/scenes/city/me_linh_square.py" "$log" shot=bay mo=1 nat=1 natc=40,140 natr=200 az=274 el=22 haze=22000 \
  nleaf=60000 nfly=40 lm=1 lk=1.2 lglow=.32 vstep=3 anim=1 gom=745 "$@"
show_log "$log" "city base"
