#!/bin/bash
# Ghép ảnh thật và bản dựng của cùng một góc nhìn: scripts/compare_view.sh A [hstack]  -> render/stills/cmp_A.jpg
cd "$(dirname "$0")/../ep01_tran_hung_dao" || exit
ffmpeg -v error -y -i "data/melinh/persp_$1.jpg" -i "render/stills/ml_$1.jpg" \
  -filter_complex "[0]scale=1200:-1[a];[1]scale=1200:-1[b];[a][b]${2:-vstack}" -q:v 2 "render/stills/cmp_$1.jpg"
