#!/bin/bash
# Cảnh Trái Đất: trọn dáng nước Việt Nam nhìn từ quỹ đạo, rồi hạ xuống cửa Bạch Đằng.
# Bảng dựng dùng khung 1-276; cả cú tới tận bãi cọc là 542 khung (LAST=542).
#   scripts/render_earth.sh                                          bản cuối, vào render/frames/earth
#   OUT=motion/earth SPP=8 PCT=75 STEPS="4 2" scripts/render_earth.sh   bản xem chuyển động
# Lượt đầu 4 khung lấy 1 để soi, sau đó lấp đầy; khung đã có không dựng lại. Đổi đường máy thì dời thư mục khung cũ đi trước.
source "$(dirname "$0")/blender.sh"
out=${OUT:-earth} last=${LAST:-276}
frames="$EP/render/frames/$out"
mkdir -p "$frames"
for step in ${STEPS:-4 2 1}; do
  run_blender "$EP/scenes/orbit/earth_descent.py" "$EP/render/log/earth.txt" "spp=${SPP:-20}" "pct=${PCT:-100}" "step=$step" "last=$last" "out=$out"
done
echo "khung: $(ls "$frames" | wc -l) (cần $last nếu dựng đủ)"
