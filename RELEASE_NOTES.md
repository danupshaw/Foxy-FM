# Foxy FM 0.2.0 — controls, discovery and reliability

- Redesigned Controls page with warm fox styling, selected-player artwork, volume slider, transport controls, Now Playing and last-command diagnostics.
- Added previous/next track, explicit source-to-destination music transfer, and native group transport when supported.
- Automatically recognize Alexa speaker groups using provider device metadata, not entity names. New Settings page lets you show/hide Echo devices, groups and other media players, with optional aliases and group membership controls.
- Improved live refresh, friendly-name recovery after restart, bounded group event batching and Musixmatch search links. History and existing webhook/settings are preserved.
- Renamed Save selection to Remember defaults; saves preferences without playback. Song commands can include an optional album hint.
- Update and restart Home Assistant; keep your original YAML installation until migration is verified. Real Alexa move/stop behavior, exact catalog matching and lyrics-site availability still need live testing. Final selected DJ artwork is pending approval.
