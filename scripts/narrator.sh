#!/usr/bin/env bash
# Giọng người kể của tập 1, đọc trên card đồ họa (chừng 7 GB bộ nhớ card, đừng chạy lúc đang dựng hình).
# Cần: python -m venv .venv-voice
#      .venv-voice/Scripts/python -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
#      .venv-voice/Scripts/python -m pip install voxcpm==2.0.3 soundfile
# Môi trường ấy nằm chỗ khác thì đặt biến VOICE_PYTHON. Lần đầu nó tải mô hình, khoảng 5 GB.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONUTF8=1
exec "${VOICE_PYTHON:-$root/.venv-voice/Scripts/python.exe}" "$root/ep01_tran_hung_dao/sound/narrator.py" "$@"
