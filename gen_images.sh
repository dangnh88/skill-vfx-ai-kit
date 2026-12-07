#!/bin/bash
# Generate every sprite in prompts.txt with the Codex CLI (its built-in image generation).
#
#   ./gen_images.sh [output_dir] [parallel_jobs]      # defaults: images 4
#
# Needs: codex CLI, logged in (https://github.com/openai/codex). Each line of prompts.txt is
# "file | subject"; the prompt sent is PREFIX + subject + a save instruction. Files that already
# exist are skipped, so you can delete one bad image and run again to redraw just that one.
# Files named bg-*.png are backgrounds (the floor under the effects): they get no PREFIX.
# Set LUNAR_REFERENCE, TIDEBREAKER_REFERENCE, CELESTIAL_REFERENCE, FAN_REFERENCE, SEAL_REFERENCE, LOTUS_REFERENCE, ORRERY_REFERENCE or METEORFALL_REFERENCE for concept art.
set -uo pipefail

KIT="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:-$KIT/images}"
JOBS="${2:-4}"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
if [[ -n "${LUNAR_REFERENCE:-}" && "$LUNAR_REFERENCE" != /* ]]; then
  LUNAR_REFERENCE="$PWD/$LUNAR_REFERENCE"
fi
if [[ -n "${TIDEBREAKER_REFERENCE:-}" && "$TIDEBREAKER_REFERENCE" != /* ]]; then
  TIDEBREAKER_REFERENCE="$PWD/$TIDEBREAKER_REFERENCE"
fi
if [[ -n "${CELESTIAL_REFERENCE:-}" && "$CELESTIAL_REFERENCE" != /* ]]; then
  CELESTIAL_REFERENCE="$PWD/$CELESTIAL_REFERENCE"
fi
if [[ -n "${FAN_REFERENCE:-}" && "$FAN_REFERENCE" != /* ]]; then
  FAN_REFERENCE="$PWD/$FAN_REFERENCE"
fi
if [[ -n "${SEAL_REFERENCE:-}" && "$SEAL_REFERENCE" != /* ]]; then
  SEAL_REFERENCE="$PWD/$SEAL_REFERENCE"
fi
if [[ -n "${LOTUS_REFERENCE:-}" && "$LOTUS_REFERENCE" != /* ]]; then
  LOTUS_REFERENCE="$PWD/$LOTUS_REFERENCE"
fi

if [[ -n "${ORRERY_REFERENCE:-}" && "$ORRERY_REFERENCE" != /* ]]; then
  ORRERY_REFERENCE="$PWD/$ORRERY_REFERENCE"
fi

if [[ -n "${METEORFALL_REFERENCE:-}" && "$METEORFALL_REFERENCE" != /* ]]; then
  METEORFALL_REFERENCE="$PWD/$METEORFALL_REFERENCE"
fi

gen() {
  local file="$1" subject="$2"
  local path="$OUT/$file"
  local -a args=(--sandbox workspace-write --skip-git-repo-check)
  if [[ "$file" == lunar-* && -n "${LUNAR_REFERENCE:-}" ]]; then
    args+=(--image "$LUNAR_REFERENCE")
  elif [[ "$file" == tidebreaker-* && -n "${TIDEBREAKER_REFERENCE:-}" ]]; then
    args+=(--image "$TIDEBREAKER_REFERENCE")
  elif [[ "$file" == celestial-charge.png ]]; then
    args+=(--image "$OUT/celestial-cultivator.png")
  elif [[ "$file" == celestial-* && -n "${CELESTIAL_REFERENCE:-}" ]]; then
    args+=(--image "$CELESTIAL_REFERENCE")
  elif [[ "$file" == heavenly-* && -n "${FAN_REFERENCE:-}" ]]; then
    args+=(--image "$FAN_REFERENCE")
  elif [[ "$file" == seal-press.png ]]; then
    args+=(--image "$OUT/seal-summon.png")
  elif [[ "$file" == seal-* && -n "${SEAL_REFERENCE:-}" ]]; then
    args+=(--image "$SEAL_REFERENCE")
  elif [[ "$file" == meteorfall-* && -n "${METEORFALL_REFERENCE:-}" ]]; then
    args+=(--image "$METEORFALL_REFERENCE")
  elif [[ "$file" == astral-* && -n "${ORRERY_REFERENCE:-}" ]]; then
    args+=(--image "$ORRERY_REFERENCE")
  elif [[ "$file" == lotus-* && -n "${LOTUS_REFERENCE:-}" ]]; then
    args+=(--image "$LOTUS_REFERENCE")
  fi
  local prompt="$PREFIX $subject Save the image as $path . Do not write any code files, just generate and save the image."
  [[ "$file" == bg-* ]] && prompt="$subject Save the image as $path . Do not write any code files, just generate and save the image."
  printf '%s' "$prompt" | (cd "$OUT" && codex exec "${args[@]}" -) > "$OUT/.${file%.png}.log" 2>&1
  if [[ -f "$path" ]] && file "$path" | grep -q 'PNG image'; then
    echo "OK   $file"
  else
    echo "FAIL $file (log: $OUT/.${file%.png}.log)"
  fi
}

for prompts in "$KIT/prompts.txt" "$KIT/lunar_judgment/prompts.txt" "$KIT/tidebreaker_leviathan/prompts.txt" \
               "$KIT/ten_thousand_swords_return/prompts.txt" "$KIT/heavenly_sword_fan/prompts.txt" \
               "$KIT/celestial_seal/prompts.txt" "$KIT/crimson_lotus_eruption/prompts.txt" "$KIT/astral_orrery/prompts.txt" "$KIT/meteorfall/prompts.txt"; do
  [[ -f "$prompts" ]] || continue
  PREFIX="$(sed -n 's/^# PREFIX = //p' "$prompts")"
  while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] && continue
    file="$(echo "${line%%|*}" | xargs)"
    subject="$(echo "${line#*|}" | sed 's/^ *//')"
    [[ -f "$OUT/$file" ]] && { echo "skip $file (exists)"; continue; }
    if [[ "$file" == celestial-charge.png ]]; then
      wait
      [[ -f "$OUT/celestial-cultivator.png" ]] || { echo "Missing the pointing pose for $file"; exit 1; }
    elif [[ "$file" == seal-press.png ]]; then
      wait
      [[ -f "$OUT/seal-summon.png" ]] || { echo "Missing the raised hand pose for $file"; exit 1; }
    fi
    gen "$file" "$subject" &
    while [[ $(jobs -rp | wc -l) -ge $JOBS ]]; do sleep 2; done
  done < "$prompts"
done
wait
