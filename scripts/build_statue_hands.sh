#!/bin/bash
# Hai bàn tay tượng: xuất bàn tay mẫu -> uốn cho trùng ảnh -> tạc. Sau đó chạy scripts/build_statue.sh
# scripts/build_statue_hands.sh [export=1]   (export=1: xuất lại bàn tay mẫu bằng Blender)
source "$(dirname "$0")/blender.sh"
export PYTHONIOENCODING=utf-8
if [ "$1" = "export=1" ] || [ ! -f "$EP/data/melinh/hand_rig.npz" ]; then
  log="$EP/render/log/export_hand.txt"
  run_blender "$EP/scenes/city/export_hand.py" "$log"
  show_log "$log" "hand_rig"
fi
cd "$EP/tools" && python fit_hands.py && python sculpt_hands.py
