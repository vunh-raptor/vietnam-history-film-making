#!/bin/bash
# Cảnh hạ từ quỹ đạo xuống bãi cọc (480 khung, 20 giây). Lượt đầu 4 khung lấy 1 để soi, sau đó lấp đầy; khung đã có không dựng lại.
# Bản nét hơn: SPP=64 (dời thư mục render/frames/earth cũ đi trước).
source "$(dirname "$0")/blender.sh"
frames="$EP/render/frames/earth" total=480
mkdir -p "$frames"
for step in ${STEPS:-4 2 1 1}; do
  [ "$(ls "$frames" | wc -l)" -ge $total ] && break
  run_blender "$EP/scenes/orbit/earth_descent.py" "$EP/render/log/earth.txt" "spp=${SPP:-20}" "pct=${PCT:-100}" "step=$step"
done
echo "khung: $(ls "$frames" | wc -l)/$total"
