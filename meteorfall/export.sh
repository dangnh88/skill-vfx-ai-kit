#!/bin/sh
# Run from the repository root after rendering all 180 HD frames.
set -eu
src=build/meteorfall-hd-frames
out=media/meteorfall
[ "$(find "$src" -name '*.png' | wc -l)" -eq 180 ] || { echo "Expected 180 HD frames." >&2; exit 1; }
cp "$src/108.png" "$out-peak.png"
encode() {
  ffmpeg -v error -y -framerate 60 -i "$src/%03d.png" -i meteorfall/meteorfall.wav \
    -vf "$2,scale=out_color_matrix=bt709,format=yuv420p" -af "$3" \
    -r 60 -fps_mode cfr -c:v libx264 -preset fast -crf 15 -colorspace bt709 -color_trc bt709 \
    -color_primaries bt709 -c:a aac -b:a 192k -movflags +faststart "$1"
}
encode "$out.mp4" null anull
encode "$out-x.mp4" 'split[still][cast];[still]trim=start_frame=108:end_frame=109,loop=loop=38:size=1:start=0,settb=1/60,setpts=N[cover];[cover][cast]concat=n=2:v=1:a=0,settb=1/60,setpts=N' 'adelay=650:all=1'
