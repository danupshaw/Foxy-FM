#!/bin/bash

echo "ARGS: $1 | $2 | $3 | $4 | $5 | $6 | $7 | $8" > /tmp/foxy_debug.log
echo "Running playback log..." >> /tmp/foxy_debug.log

TITLE="$1"
ARTIST="$2"
TIMESTAMP="$3"
PICTURE="$4"
TYPE="$5"
ECHO_USED="$6"
LYRICS_URL="$7"
MUSIXMATCH_URL="$8"

FILE="/config/www/foxy_fm/playback_history.json"
TMP="/tmp/foxy_tmp.json"

# Create new entry as JSON
NEW=$(jq -n \
  --arg title "$TITLE" \
  --arg artist "$ARTIST" \
  --arg timestamp "$TIMESTAMP" \
  --arg picture "$PICTURE" \
  --arg media_type "$TYPE" \
  --arg echo_used "$ECHO_USED" \
  --arg lyrics_url "$LYRICS_URL" \
  --arg musixmatch_url "$MUSIXMATCH_URL" \
  '{
    "timestamp": $timestamp,
    "media_type": $media_type,
    "media_title": $title,
    "artist": $artist,
    "echo_used": $echo_used,
    "entity_picture": $picture,
    "lyrics_url": $lyrics_url,
    "musixmatch_url": $musixmatch_url
  }')

# Make sure the log file exists
[ ! -f "$FILE" ] && echo "[]" > "$FILE"

# Check for duplicates
EXIST=$(jq --argjson new "$NEW" '
  map(select(.timestamp == $new.timestamp and
             .media_title == $new.media_title and
             .artist == $new.artist)) | length > 0' "$FILE")

# Add to top if not a duplicate
if [ "$EXIST" = "false" ]; then
  jq --argjson new "$NEW" '[$new] + . | .[:50]' "$FILE" > "$TMP" && mv "$TMP" "$FILE"
  echo "Wrote to file." >> /tmp/foxy_debug.log
fi
