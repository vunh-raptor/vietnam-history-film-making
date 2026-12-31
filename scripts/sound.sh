#!/usr/bin/env bash
# Tiếng của tập 1. Không nêu tên đoạn thì trộn cả phim; nêu tên (climax, ending…) thì chỉ trộn đoạn ấy ra render/sound/parts.
# Cần: python -m venv .venv-sound && .venv-sound/Scripts/python -m pip install numpy scipy soundfile pyloudnorm pillow ai-edge-litert
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONUTF8=1 TF_CPP_MIN_LOG_LEVEL=3 PYTHONPATH="$(cygpath -w "$root/.claude/skills/film-sound/scripts")"
exec "$root/.venv-sound/Scripts/python.exe" "$root/ep01_tran_hung_dao/sound/score.py" "$@"
