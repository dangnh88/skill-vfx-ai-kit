#!/bin/sh
# Run from the repository root. Keep the full cast, replay and sound in sync.
set -eu
out=${1:-media}/celestial-seal-x
ffmpeg -v error -n -i media/celestial-seal-showcase.mp4 \
  -filter_complex '[0:v]split[still][cast];[still]trim=start_frame=120:end_frame=121,setpts=PTS-STARTPTS,loop=loop=38:size=1:start=0,settb=1/60,setpts=N[cover];[cover][cast]concat=n=2:v=1:a=0,settb=1/60,setpts=N[v];[0:a]atrim=end=9,adelay=650:all=1[a]' \
  -map '[v]' -map '[a]' -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -r 60 -fps_mode cfr \
  -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
# The silent loop uses just the full-speed cast after the cover.
ffmpeg -v error -n -i "$out.mp4" \
  -filter_complex 'trim=end_frame=219,fps=20,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle' \
  -loop 0 "$out.gif"
