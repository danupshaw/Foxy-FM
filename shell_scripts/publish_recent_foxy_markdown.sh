#!/bin/bash

FILE="/config/www/foxy_fm/markdown_output.txt"
TOPIC="foxy_fm/recent_markdown/state"

MARKDOWN=$(cat "$FILE")
mosquitto_pub -h localhost -t "$TOPIC" -m "$MARKDOWN" -r
