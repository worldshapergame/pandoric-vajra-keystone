#!/bin/bash
# Resumable final render: bash scripts/render_all.sh film.blend raw_dir
# A sparse pass over every shot comes first, so the whole film can be judged early; the second pass doubles the frames where parts move fastest.
# The frames between are synthesised from exact motion vectors (scripts/temporal.py).
# Finished frames are skipped. A shot whose renderer was killed (out of memory, reboot) is taken up again until every frame is there.
cd "$(dirname "$0")"
L="floor:4 title:6 orbit:4 sun:4 key:4 gears:4 faces:4 shell:4 gimbal:4 lotus:4 hive:4 prongs:4 core:4 palace:4 final:4
   gears:2 shell:2 gimbal:2 lotus:2 prongs:2 core:2"
# With 8 GB or more, run several at once on separate parts of the list: SHOTS="orbit:4 hive:4" bash scripts/render_all.sh ...
for s in ${SHOTS:-$L}; do
  for try in 1 2 3 4 5 6; do
    blender -b "$1" --python-exit-code 1 -P render.py -- "$2" final 100 4 $s 2>&1 | grep --line-buffered -E "^FRAME|Error|error"
    [ "${PIPESTATUS[0]}" = 0 ] && break
    echo "RETRY $s after exit, attempt $try"; sleep 5
  done
done
echo ALLDONE
