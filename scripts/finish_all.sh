#!/bin/bash
# Finishing: bash scripts/finish_all.sh raw_dir lut.cube work_dir mix.wav out.mp4   (needs ffmpeg; PY = python with numpy, opencv, OpenEXR, shapely, pillow, fonttools, uharfbuzz)
set -e; cd "$(dirname "$0")/.."; RAW=$1; CUBE=$2; W=$3; MIX=$4; OUT=$5; PY=${PY:-python3}; mkdir -p "$W"
S="floor title orbit sun key gears faces shell gimbal lotus hive prongs core palace final end"
for s in $S; do [ -f "$W/$s.mkv" ] || echo $s; done | xargs -r -P "${JOBS:-2}" -I{} $PY scripts/post.py shot "$RAW" "$CUBE" "$W" {}
for s in $S; do echo "file '$W/$s.mkv'"; done > "$W/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$MIX" -map 0:v -map 1:a \
  -vf "scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset "${PRESET:-medium}" -profile:v high -level 4.1 -crf "${CRF:-19}" -maxrate 6600k -bufsize 13M -tune film -g 48 -bf 3 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart -metadata title="Pandoric: The Vajra Keystone" "$OUT"
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,channels,nb_frames -of compact "$OUT"
