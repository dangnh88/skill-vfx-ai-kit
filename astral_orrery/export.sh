#!/bin/sh
# Export the cast, a sound-synced social edit and a small looping preview.
set -eu
src=build/astral-orrery-hd-frames
out=media/astral-orrery
sound=astral_orrery/astral-orrery.wav
[ "$(find "$src" -name '*.png' | wc -l)" -eq 180 ] || { echo "Render the 180 HD frames first." >&2; exit 1; }
cp -n "$src/114.png" "$out-peak.png"
encode() {
  ffmpeg -v error -n -framerate 60 -i "$src/%03d.png" -i "$sound" \
    -vf "$2,scale=out_color_matrix=bt709,format=yuv420p" -af "$3" \
    -r 60 -fps_mode cfr -c:v libx264 -preset fast -crf 16 -colorspace bt709 -color_trc bt709 \
    -color_primaries bt709 -c:a aac -b:a 192k -movflags +faststart "$1"
}
encode "$out.mp4" null anull
# Keep the social cover on screen for 39 frames, then restart the entire cast.
encode "$out-x.mp4" 'split[still][cast];[still]trim=start_frame=114:end_frame=115,loop=loop=38:size=1:start=0,settb=1/60,setpts=N[cover];[cover][cast]concat=n=2:v=1:a=0,settb=1/60,setpts=N' 'adelay=650:all=1'
ffmpeg -v error -n -i "$out-x.mp4" \
  -filter_complex 'fps=20,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle' \
  -loop 0 "$out-x.gif"
python3 astral_orrery/verify.py --media
