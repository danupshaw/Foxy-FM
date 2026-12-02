# Foxy FM

Private Home Assistant music launcher and playback history project.

## Original baseline — 2026-12-02

This commit captures the pre-refactoring implementation from the live Home Assistant instance. No live changes or repairs were made. Dedicated source and generated web/history files retain their config-relative paths and the original text returned by HA-MCP, including historical defects and obsolete implementations.

- `packages/`: launcher, playback history, Apple Music Shortcut packages.
- `shell_scripts/`, `python_scripts/`: active and historical backend code.
- `templates/`: Echo friendly-name maps.
- `www/`: original generated HTML, JSON playback history, Markdown, legacy frontend and lyrics assets.
- `exports/`: Players dashboard configuration as JSON, selected UI helper configurations and related registered resources; extracted relevant blocks from shared scripts and automations. These exports are reference material, not drop-in replacements for shared files.

## Scope and limitations

This is a source baseline, not a full Home Assistant backup. File permissions, timestamps, runtime states, installed integration binaries, secrets, external iOS Shortcut definitions and unrelated shared configuration are not included. Executable-mode metadata was not available through the file API. Apple Music temporary files (apple_music_url.txt, apple_music_parsed.txt, apple_test.txt, debug_url.log) could not be read under the current allowlist and are not committed. The unrelated templates/templates.yaml has no matching Foxy references in the targeted search; sensors.yaml contains an Echo Test command-line sensor but no demonstrated Foxy dependency. Shared configuration exports include only matching blocks. Third-party lyrics JS is archived privately as found; licensing has not been assessed. Named webhook IDs and historical listening data remain in this private snapshot; do not publish without review. Basic credential pattern screening is not an exhaustive security audit.

Excluded by automated credential screening: none among exported files.

Known issues include malformed track fingerprint, legacy unavailable scripts, invalid Markdown read_file filter, retained MQTT stale-data risk, duplicate dashboard controls, and move-music selection defects. No functionality has been tested or changed in this baseline.

## Original README

# Foxy-FM
Home Assistant dashboard and integration that allows for the control of music on echo devices through Home Assistant by typing in song information and automatically sending it to an echo or echo groups. The Alexa media player text to speech function.

