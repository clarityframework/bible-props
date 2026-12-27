#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
for scene in "${@:-cloister nave}"; do
  for name in $scene; do
    case "$name" in cloister|nave) ;; *) exit 1 ;; esac
    python src/film.py "$name" | tee "out/$name.rgb" | ffmpeg -v error -nostdin -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i pipe:0 -an -c:v libx264 -threads 2 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart "out/$name.mp4"
    ffmpeg -v error -nostdin -y -i "out/$name.mp4" -f rawvideo -pix_fmt rgb24 "out/$name.decoded.rgb"
    python src/measure.py "out/$name.rgb" "out/$name.decoded.rgb"
  done
done
