#!/bin/bash
# Phần chung của các lệnh chạy Blender không cửa sổ. Nạp bằng: source "$(dirname "$0")/blender.sh"
# Máy 16 GB RAM: mỗi lúc chỉ chạy một Blender.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EP="$ROOT/ep01_tran_hung_dao"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"

# run_blender <kịch bản .py> <nhật ký> [tham số key=value ...]
run_blender() {
  local script=$1 log=$2
  shift 2
  mkdir -p "$(dirname "$log")"
  "$BLENDER" -b --python "$script" -- "$@" </dev/null >"$log" 2>&1
}

# show_log <nhật ký> <mẫu grep thêm> [số dòng]: lỗi và các dòng đáng xem
show_log() {
  grep -E "Error|Traceback|File \"|, line [0-9]|DONE|$2" "$1" | grep -v -i "hipew\|oneapi\|mpfb.init" | tail -"${3:-14}"
}
