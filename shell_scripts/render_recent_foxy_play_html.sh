#!/bin/bash

JSON_FILE="/config/www/foxy_fm/playback_history.json"
OUTPUT_FILE="/config/www/foxy_fm/markdown_render.html"

# Start HTML
echo "<html><head><meta charset=\"UTF-8\">
<link href=\"https://fonts.googleapis.com/css2?family=Playwrite+AU+SA:wght@100..400&display=swap\" rel=\"stylesheet\">
<style>
  html, body {
    margin: 0;
    padding: 0;
    max-width: 100%;
    overflow-x: hidden;
    background-color: #fff;
    color: #000;
    font-family: 'Playwrite AU SA', monaco, sans-serif !important;
    font-size: 14px;
    line-height: 1.4;
  }
  a { text-decoration: none; color: #1a73e8; }
  .entry { display: flex; align-items: center; margin: 8px; }
  .art { width: 50px; height: 50px; flex-shrink: 0; border-radius: 6px; object-fit: cover; }
  .details { margin-left: 12px; flex-grow: 1; }
  .details div { margin: 2px 0; }

  @media (prefers-color-scheme: dark) {
    html, body {
      background-color: #121212;
      color: #e0e0e0;
    }
    a {
      color: #80bfff;
    }
  }
</style>
<script>
  const params = new URLSearchParams(window.location.search);
  const theme = (params.get('theme') || '').toLowerCase();
  if (theme.includes('dark')) {
    const style = document.querySelector('style');
    style.innerHTML = style.innerHTML
      .replace('#fff', '#121212')
      .replace('#000', '#e0e0e0')
      .replace('#1a73e8', '#80bfff');
  }
</script>



</head><body>" > "$OUTPUT_FILE"

# Extract TSV from JSON (limit to 30 entries)
jq -r '
  .[:30] | .[] |
    [
      .media_title,
      .artist,
      .lyrics_url,
      (.musixmatch_url // ""),
      .echo_used,
      .timestamp,
      .entity_picture
    ]
    | @tsv

' "$JSON_FILE" | while IFS=$'\t' read -r title artist lyrics_url musixmatch_url echo_used timestamp picture; do

    # Convert UTC timestamp to local time using Python
  pretty_date=$(python3 -c "from datetime import datetime, timezone; dt=datetime.fromisoformat('$timestamp').replace(tzinfo=timezone.utc); print(dt.astimezone().strftime('%b %d, %Y @ %H:%M'))")




  # Trim all leading/trailing whitespace from artist
  artist_clean=$(echo "$artist" | awk '{$1=$1};1')

  # Then encode it properly
  artist_url=$(printf "%s" "$artist_clean" | jq -sRr @uri)


  echo "<div class=\"entry\">" >> "$OUTPUT_FILE"
  echo "  <img class=\"art\" src=\"$picture\" alt=\"cover\" />" >> "$OUTPUT_FILE"
  echo "  <div class=\"details\">" >> "$OUTPUT_FILE"

  # Line 1: Title (lyrics link)
  # Line 1: Play button (styled & aligned) + lyrics link
  title_cleaned="${title//\'/}"
  artist_cleaned="${artist//\'/}"

  echo "    <div style=\"display: flex; align-items: center;\">" >> "$OUTPUT_FILE"
  echo "      <button style=\"margin-right: 6px; border: none; background: none; cursor: pointer; display: flex; align-items: center; padding: 0;\" onclick=\"sendToHA('$title_cleaned', '$artist_cleaned')\">" >> "$OUTPUT_FILE"
  echo "        <svg viewBox=\"0 0 24 24\" fill=\"#1a73e8\" xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\">" >> "$OUTPUT_FILE"
  echo "          <path d=\"M8 5v14l11-7z\"/>" >> "$OUTPUT_FILE"
  echo "        </svg>" >> "$OUTPUT_FILE"
  echo "      </button>" >> "$OUTPUT_FILE"
  echo "      <a href=\"$lyrics_url\" target=\"_blank\" rel=\"noopener noreferrer\"><strong>$title</strong></a>" >> "$OUTPUT_FILE"
  echo "    </div>" >> "$OUTPUT_FILE"


  # Line 2: Hamburger button to send lyrics link
  echo "      <button style=\"border: none; background: none; cursor: pointer; padding: 0; margin-right: 8px; transform: translate(1px, -1px);\" onclick=\"sendLyrics('$musixmatch_url')\">" >> "$OUTPUT_FILE"
  echo "        <svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 24 24\" width=\"18\" height=\"18\" fill=\"none\" stroke=\"#888\" stroke-width=\"2\" stroke-linecap=\"round\">" >> "$OUTPUT_FILE"
  echo "          <path d=\"M3 6h18\" />" >> "$OUTPUT_FILE"
  echo "          <path d=\"M3 12h18\" />" >> "$OUTPUT_FILE"
  echo "          <path d=\"M3 18h18\" />" >> "$OUTPUT_FILE"
  echo "        </svg>" >> "$OUTPUT_FILE"
  echo "      </button>" >> "$OUTPUT_FILE"

  # Artist name link
  echo "      <a href=\"https://music.apple.com/us/search?term=$artist_url\" target=\"_blank\" rel=\"noopener noreferrer\"><strong>$artist</strong></a>" >> "$OUTPUT_FILE"

  echo "    </div>" >> "$OUTPUT_FILE"




  # Line 3: Echo used + timestamp
  echo "    <div style=\"font-size: 12px; color: #666;\">$echo_used – $pretty_date</div>" >> "$OUTPUT_FILE"

  echo "  </div>" >> "$OUTPUT_FILE"
  echo "</div>" >> "$OUTPUT_FILE"

done

# Add JS function to trigger webhook
echo "<script>
function sendToHA(title, artist) {
  fetch('/api/webhook/foxy_fm_set_song_inputs', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      title: title,
      artist: artist
    })
  });
}
</script>" >> "$OUTPUT_FILE"

echo "<script>
function openInBrowser(url) {
  window.open(url, '_blank');
}

function sendLyrics(url) {
  fetch('/api/webhook/foxy_fm_set_lyrics_link', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url: url })
  });
}
</script>" >> "$OUTPUT_FILE"


# End HTML
echo "</body></html>" >> "$OUTPUT_FILE"

