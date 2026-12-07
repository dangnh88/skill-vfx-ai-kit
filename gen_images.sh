#!/bin/bash
# Generate every sprite in prompts.txt with the Codex CLI (its built-in image generation).
#
#   ./gen_images.sh [output_dir] [parallel_jobs]      # defaults: images 4
#
# Needs: codex CLI, logged in (https://github.com/openai/codex). Each line of prompts.txt is
# "file | subject"; the prompt sent is PREFIX + subject + a save instruction. Files that already
# exist are skipped, so you can delete one bad image and run again to redraw just that one.
# Files named bg-*.png are backgrounds (the floor under the effects): they get no PREFIX.
set -uo pipefail

KIT="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:-$KIT/images}"
JOBS="${2:-4}"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
PREFIX="$(sed -n 's/^# PREFIX = //p' "$KIT/prompts.txt")"

gen() {
  local file="$1" subject="$2"
  local path="$OUT/$file"
  local prompt="$PREFIX $subject Save the image as $path . Do not write any code files, just generate and save the image."
  [[ "$file" == bg-* ]] && prompt="$subject Save the image as $path . Do not write any code files, just generate and save the image."
  printf '%s' "$prompt" | (cd "$OUT" && codex exec --sandbox workspace-write --skip-git-repo-check -) > "$OUT/.${file%.png}.log" 2>&1
  if [[ -f "$path" ]] && file "$path" | grep -q 'PNG image'; then
    echo "OK   $file"
  else
    echo "FAIL $file (log: $OUT/.${file%.png}.log)"
  fi
}

while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue
  file="$(echo "${line%%|*}" | xargs)"
  subject="$(echo "${line#*|}" | sed 's/^ *//')"
  [[ -f "$OUT/$file" ]] && { echo "skip $file (exists)"; continue; }
  gen "$file" "$subject" &
  while [[ $(jobs -rp | wc -l) -ge $JOBS ]]; do sleep 2; done
done < "$KIT/prompts.txt"
wait
