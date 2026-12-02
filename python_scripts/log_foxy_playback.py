# log_foxy_playback.py
# Logs media playback history to a JSON file
# ➤ JSON file path: /config/www/foxy_fm/playback_history.json

import json

filename = "/config/www/foxy_fm/playback_history.json"

# Incoming variables from HA automation
title = data.get("title")
artist = data.get("artist")
media_type = data.get("media_type")
echo_used = data.get("echo_used")
picture = data.get("picture")
timestamp = data.get("timestamp")  # ISO timestamp, from media_position_updated_at

new_entry = {
    "timestamp": timestamp,
    "media_type": media_type,
    "media_title": title,
    "artist": artist,
    "echo_used": echo_used,
    "entity_picture": picture
}

# Load existing playback history
try:
    with open(filename, "r") as f:
        history = json.load(f)
except Exception:
    history = []

# Deduplicate by timestamp + artist + title
duplicate = any(
    entry["media_title"] == new_entry["media_title"] and
    entry["artist"] == new_entry["artist"] and
    entry["timestamp"] == new_entry["timestamp"]
    for entry in history
)

if not duplicate:
    history.insert(0, new_entry)  # Add new entry to the top
    history = history[:50]        # Keep only the last 50
    with open(filename, "w") as f:
        json.dump(history, f, indent=2)
