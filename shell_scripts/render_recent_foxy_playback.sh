#!/bin/bash

FILE="/config/www/foxy_fm/playback_history.json"
OUT="/config/www/foxy_fm/markdown_output.txt"

MARKDOWN=$(jq -r '
  .[:5] | map(
    "▶️ ![cover](" + .entity_picture + ") " +
    "[" + .artist + "](https://music.apple.com/us/search?term=" +
      (.artist | ascii_downcase | gsub("^the "; "") | gsub("[^a-z0-9]"; "")) + ") – " +
    "[" + .media_title + "](" + .lyrics_url + ") – Echo: " + .echo_used + " – " +
    (try (.timestamp | fromdate | strftime("%H:%M — %b %-d, %Y")) // "unknown")
  ) | join("\n")
' "$FILE")

echo "$MARKDOWN" > "$OUT"
