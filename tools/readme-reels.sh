#!/usr/bin/env bash
# Two matched seven-second loops. The footage is the campus's own Cycles
# animation. Each preview also has a still for readers preferring less motion.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p docs/media
for path in willow jun; do
  if [[ $path = willow ]]; then
    starts=(3 117 416 523)
  else
    starts=(0 59 402 593)
  fi
  graph=""
  for i in {0..3}; do
    graph+="[0:v]trim=start_frame=${starts[i]}:end_frame=$((starts[i] + 42)),setpts=PTS-STARTPTS[v$i];"
  done
  graph+="[v0][v1][v2][v3]concat=n=4:v=1:a=0,fps=12,crop=1440:888,scale=528:326:flags=lanczos,setsar=1[film]"
  ffmpeg -v error -nostdin -y -threads 2 -i "public/paths/$path.mp4" -filter_complex_threads 1 \
    -filter_complex "$graph" -map '[film]' -an -c:v libwebp_anim -q:v 69 -compression_level 4 \
    -pix_fmt yuv420p -loop 0 -threads 1 -fps_mode passthrough "docs/media/$path.webp"
  ffmpeg -v error -nostdin -y -ss 0.72 -threads 2 -i "public/paths/$path.mp4" \
    -an -vf 'crop=1440:888,scale=704:434:flags=lanczos,setsar=1' -c:v libwebp \
    -q:v 88 -frames:v 1 "docs/media/$path-still.webp"
  du -h docs/media/"$path"*.webp
done
