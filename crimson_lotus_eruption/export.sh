#!/bin/sh
# Both clips share the same 120 Hz source. Run from the repository root.
set -eu
slug=crimson-lotus-eruption
frames=build/$slug-slow-hd-frames
sound=crimson_lotus_eruption/$slug.wav
test "$(find "$frames" -name '*.png' | wc -l)" -eq 360 || {
  echo "Expected 360 frames. Run node preview.cjs crimson_lotus_eruption --canvas --movie --half-speed --hd first." >&2
  exit 1
}
cp -n "$frames/234.png" "media/$slug-peak.png"
for speed in normal slow; do
  suffix=
  # One integer timestamp per frame in the input's 1/60 time base.
  video="select='not(mod(n,2))',setpts=N"
  audio=anull
  if [ "$speed" = slow ]; then
    suffix=-slow
    video=null
    audio=asetrate=24000,aresample=48000
  fi
  ffmpeg -v error -n -framerate 60 -i "$frames/%03d.png" -i "$sound" \
    -vf "$video,scale=out_color_matrix=bt709,format=yuv420p" -af "$audio" \
    -r 60 -fps_mode cfr -c:v libx264 -crf 15 -preset fast -colorspace bt709 -color_trc bt709 -color_primaries bt709 \
    -c:a aac -b:a 192k -movflags +faststart "media/$slug$suffix.mp4"
done
ffmpeg -v error -n -i "media/$slug.mp4" \
  -filter_complex 'fps=20,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle' \
  -final_delay 45 -loop 0 "media/$slug.gif"
python3 crimson_lotus_eruption/verify.py --media
