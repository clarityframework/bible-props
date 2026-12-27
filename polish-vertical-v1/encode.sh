#!/bin/sh
set -eu
for name in tomb candle
do
  ffmpeg -hide_banner -loglevel error -y -framerate 24 -i work/film/$name/%03d.png -an -c:v libx264 -pix_fmt yuv420p -preset medium -threads 4 -crf 16 -movflags +faststart work/$name.mp4
done
