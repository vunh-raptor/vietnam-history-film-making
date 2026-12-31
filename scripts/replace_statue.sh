#!/bin/bash
# Đưa tượng vừa dựng (models/statue.blend) vào tệp thành phố models/city_base.blend: scripts/replace_statue.sh
# Bản cũ được giữ ở models/city_base_previous.blend (2,8 GB); muốn quay lại thì đổi tên ngược về.
source "$(dirname "$0")/blender.sh"
log="$EP/render/log/replace_statue.txt"
new="$EP/models/city_base_new.blend"
rm -f "$new"
"$BLENDER" -b "$EP/models/city_base.blend" --python "$EP/scenes/city/replace_statue.py" -- out=models/city_base_new.blend </dev/null >"$log" 2>&1
show_log "$log" "tượng"
if grep -q "^DONE" "$log" && [ "$(stat -c %s "$new")" -gt 2000000000 ]; then
  mv -f "$EP/models/city_base.blend" "$EP/models/city_base_previous.blend"
  mv "$new" "$EP/models/city_base.blend"
  ls -la "$EP"/models/city_base*.blend
else
  echo "KHÔNG thay được, tệp thành phố cũ còn nguyên; xem $log"
  exit 1
fi
