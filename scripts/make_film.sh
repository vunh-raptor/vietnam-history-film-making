#!/usr/bin/env bash
# Làm cả tập 1 bằng một lệnh: giọng đọc → đo giờ → bản đồ → trộn tiếng → ghép phim.
#   scripts/make_film.sh          bản nháp để xem ngay: render/EP1_draft.mp4
#   scripts/make_film.sh final    dựng nốt mọi khung Blender (nhiều giờ) rồi ghép bản cuối: render/EP1_final.mp4
# Ngắt lúc nào cũng được: chạy lại thì chỉ làm phần còn thiếu.
set -euo pipefail
source "$(dirname "$0")/blender.sh"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
mode="${1:-draft}"
[[ "$mode" == draft || "$mode" == final ]] || { echo "Chỉ có hai kiểu: draft hoặc final"; exit 2; }
PY="${PYTHON:-python}"
cd "$ROOT"
step() { echo; echo "=== $(date +%H:%M)  $*"; }
stop() { echo; echo "DỪNG: $*"; exit 1; }
trap 'echo; echo "DỪNG ở dòng $LINENO. Gửi mấy dòng cuối ở trên cho Claude, sửa xong chạy lại lệnh này thì làm tiếp."' ERR

command -v ffmpeg >/dev/null || stop "chưa có ffmpeg"
"$PY" -c "import cv2, numpy, scipy, PIL" || stop "Python thiếu gói. Chạy: pip install --user numpy scipy opencv-python pillow"

step "1/5 Giọng người kể"
if "$PY" ep01_tran_hung_dao/sound/lengths.py >/dev/null 2>&1; then
  echo "đủ rồi"
else
  if [[ -z "${VOICE_PYTHON:-}" && ! -x .venv-voice/Scripts/python.exe ]]; then
    VOICE_PYTHON="$(find "$HOME/Downloads" -maxdepth 6 -path '*/.venv-voice/Scripts/python.exe' -print -quit 2>/dev/null || true)"
    [[ -n "$VOICE_PYTHON" ]] || stop "không thấy môi trường .venv-voice (cách cài ở đầu scripts/narrator.sh)"
    export VOICE_PYTHON
  fi
  [[ -d "$HOME/.cache/huggingface/hub/models--openbmb--VoxCPM2" ]] && export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
  bash scripts/narrator.sh 2> >(grep -vE 'it/s|%\|' >&2)
fi

step "2/5 Khớp phụ đề và hình theo giọng thật"
"$PY" ep01_tran_hung_dao/sound/lengths.py

step "3/5 Bản đồ và gia phả"
map="$EP/render/map"
plate_pct=250  # 3200×1340: máy đẩy vào gấp đôi vẫn nét; mỗi tấm dựng hai bản, quang mây và có mây
for set in "map cameras_battle 306,326" "ctx cameras_context 306,326,346"; do
  read -r name camera frames <<<"$set"
  ready=yes
  for f in ${frames//,/ }; do [[ -f "$map/plates/${name}_0$f.jpg" ]] || ready=no; done
  [[ -f "$map/plates/${name}_0326_may.jpg" ]] || ready=no  # bản có mây
  grep -q "\"pct\": $plate_pct[,}]" "$map/plates/${name}_cam.json" 2>/dev/null || ready=no  # tấm nền cũ nhỏ hơn: dựng lại
  if [[ $ready == no ]]; then
    echo "dựng tấm nền $name cỡ lớn bằng Blender (vài phút)"
    run_blender "$EP/scenes/map/plates.py" "$EP/render/log/plates_$name.txt" "frames=$frames" "out=$map/plates" "name=$name" "camera=$EP/scenes/map/$camera.py" "pct=$plate_pct" spp=16 cl=1
    grep -q "DONE plates" "$EP/render/log/plates_$name.txt" || { show_log "$EP/render/log/plates_$name.txt" PLATE; stop "chưa dựng được tấm nền $name"; }
  fi
done
if [[ ! -f "$map/sprites/yuan_350.png" || ! -f "$map/sprites/viet_350.png" || ! -f "$map/sprites/stake3_000.png" ]]; then
  echo "thiếu hình tàu và cọc, dựng bằng Blender"
  run_blender "$EP/scenes/map/sprites.py" "$EP/render/log/sprites.txt" "out=$map/sprites"
fi
"$PY" ep01_tran_hung_dao/scenes/map/mapfilm.py all

step "4/5 Trộn tiếng"
sound=ok
bash scripts/sound.sh || { sound=lỗi; echo "Trộn tiếng bị lỗi; vẫn ghép phim để xem hình."; }

step "5/5 Ghép phim"
film="$EP/render/EP1_$mode.mp4"
if [[ "$mode" == final ]]; then
  [[ "$sound" == ok ]] || stop "phải trộn được tiếng rồi mới dựng bản cuối"
  before="$(stat -c %Y "$film" 2>/dev/null || echo 0)"
  bash scripts/render_film.sh
  [[ "$(stat -c %Y "$film" 2>/dev/null || echo 0)" != "$before" ]] || stop "chưa ghép được bản cuối, xem lỗi ở trên. Còn thiếu khung nào: $PY ep01_tran_hung_dao/tools/render_shots.py --plan"
else
  "$PY" ep01_tran_hung_dao/edit.py draft
fi

echo
echo "XONG: $film"
[[ "$sound" == ok ]] || echo "LƯU Ý: phim chưa có tiếng mới, vì bước trộn tiếng lỗi."
if command -v explorer.exe >/dev/null && command -v cygpath >/dev/null; then explorer.exe "$(cygpath -w "$film")" || true; fi
