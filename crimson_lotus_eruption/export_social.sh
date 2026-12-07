#!/bin/sh
# Run from the kit root after rendering the 120 Hz HD frames.
set -eu
slug=crimson-lotus-eruption
frames="$PWD/build/$slug-slow-hd-frames"
out="media/$slug-x"
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/*.png; rmdir "$tmp"' EXIT

# Hold full bloom for 39 frames (650 ms), then play the entire cast.
i=0
while [ "$i" -lt 219 ]; do
  source=234
  if [ "$i" -ge 39 ]; then source=$(( (i - 39) * 2 )); fi
  ln -s "$frames/$(printf '%03d' "$source").png" "$tmp/$(printf '%03d' "$i").png"
  i=$((i + 1))
done
ffmpeg -v error -n -framerate 60 -i "$tmp/%03d.png" -i "crimson_lotus_eruption/$slug.wav" \
  -vf 'scale=out_color_matrix=bt709,format=yuv420p' -af 'adelay=650:all=1' \
  -c:v libx264 -crf 15 -preset fast -colorspace bt709 -color_trc bt709 -color_primaries bt709 \
  -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -v error -n -framerate 60 -i "$tmp/%03d.png" \
  -filter_complex "select='not(mod(n,3))',setpts=N/(20*TB),scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  -r 20 -loop 0 "$out.gif"
