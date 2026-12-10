# Foxy FM 🦊
Music playback and management center for Home Assistant and Amazon Echo.

**Version 0.2.0 — enhanced integration test release.** Live testing is still required for provider-dependent playback operations.

## Release summary

- Redesigned Controls page with warm fox styling, selected-player artwork, volume slider, transport controls, Now Playing and last-command diagnostics.
- Added previous/next track, explicit source-to-destination music transfer, and native group transport when supported.
- Automatically recognize Alexa speaker groups using provider device metadata, not entity names. New Settings page lets you show/hide Echo devices, groups and other media players, with optional aliases and group membership controls.
- Improved live refresh, friendly-name recovery after restart, bounded group event batching and Musixmatch search links. History and existing webhook/settings are preserved.
- Renamed Save selection to Remember defaults; saves preferences without playback. Song commands can include an optional album hint.
- Update and restart Home Assistant; keep your original YAML installation until migration is verified. Real Alexa move/stop behavior, exact catalog matching and lyrics-site availability still need live testing. Final selected DJ artwork is pending approval.

## Features
- Discover Alexa Media Player media entities and select individual Echo or multiroom group; edit Alexa command aliases and confirm group membership.
- Play song/artist, album/artist, artist, playlist or custom Alexa command; pause, resume, stop, move, volume and stop-all.
- Parse Apple Music share URLs with optional autoplay; history replay fills inputs without starting playback.
- Recent playback history with album artwork and Genius, Musixmatch and artist links. History import, persistent settings, bounded history and diagnostics.
- Lightweight standalone sidebar, HA theme colors, no external frontend libraries.

## Distribution
Foxy FM is distributed through versioned GitHub releases. Add its repository URL manually as a custom integration in Home Assistant Marketplace. It is not intended for submission to the default/searchable Marketplace catalog at this stage. Public GitHub source availability is distinct from Marketplace catalog listing.

## Discovery and media-player settings
Foxy FM recognizes Alexa speaker groups using registry hardware metadata (including the Speaker Group model) and discovers all registry media players. No required device name prefix. Other media players are opt-in. Settings provides show/hide, bulk visibility, optional Alexa aliases and explicit type/group membership overrides. Preferences are keyed by registry identity where possible. Upstream Alexa Media Player must expose new devices to Home Assistant. Visibility and Alexa history logging are separate. Non-Alexa players support standard transport and volume when advertised; Alexa voice playback and move require a compatible Echo. Newly discovered devices with unfamiliar hardware models can be explicitly classified.

## Dependencies and install
Home Assistant Core 2026.11+ and [Alexa Media Player](https://github.com/alandtse/alexa_media_player) (previous installation used 5.23.0; live compatibility must be tested), configured Echo devices and Amazon groups, and an Apple Music account linked to Alexa for playback. Apple Music metadata uses public HTTPS pages with no paid API; page format changes may break parsing. Lyrics links are best-effort, with no scraping of lyric text. No extra Python packages, MQTT, shell tools, third-party cards, File sensors or manually created helpers are required by the new integration.

1. Back up Home Assistant. In Marketplace add this GitHub URL as a custom integration repository (https://github.com/danupshaw/Foxy-FM), choose integration type, download a verified release and restart.
2. Settings > Devices & services > Add integration > Foxy FM. Open its sidebar panel (admin only).
3. Choose an available individual Echo and, optionally, a group. Use Settings to adjust the Apple Music provider phrase and Alexa command names; group friendly names may differ from Alexa voice names. Use Settings > Media players for visibility, optional aliases, device type overrides and confirmed membership checkboxes. Group recognition uses hardware model metadata; reported group membership is used during playback.
4. Test individual playback then group transport and volume. Actual Alexa execution is not confirmed merely by a successful HA action response. Metadata and history are not proof of playback.
5. For migration, copy the old playback_history.json locally and import via History. This validates and bounds imported data, never modifies the old file. Existing YAML, webhooks and dashboard remain untouched. Keep legacy installation intact until all new functions and history retention are verified; then back up and safely remove only the obsolete Foxy FM files/entities and public history files. Do not blindly delete unrelated configuration.

## Apple Music iOS Shortcut
In Apple Shortcuts create **Foxy FM**, enable Show in Share Sheet with URLs input, then add Get URLs from Input (Shortcut Input), Get Item from List (First), and Set Variable (Music URL). Do not URL encode the entire link; preserve ?i= and query delimiters. Add lists of exact discovered entity IDs or simply save a default target in the panel. For optional selection use Choose from List for individual Echo and group (empty group string for None), and Ask for Input (Number) or a predefined volume list with values 0–100. In Guide copy the generated private webhook URL (use a trusted LAN/VPN HA address). Add URL, Get Contents of URL: POST, JSON. Fields:
- url (Text): Music URL
- device (Text, optional): chosen individual Echo entity ID
- group (Text, optional): chosen group entity ID or empty string
- volume (Number, optional): 0–100
- play (Boolean, optional): false until verified, true to request autoplay; Settings must separately allow autoplay.

This replaces the original two-webhook sequence. It is a single bounded request; no old shared temporary files or race between two webhooks. Local-only secret URL is a capability: keep it private, do not publish or expose it through an unrestricted reverse proxy. No long-lived access token is required. The existing Shortcut is unchanged; create this as a separate Shortcut for testing.

## Architecture and performance
One config entry; registry-indexed state listener for discovered Alexa media players only, registry-change debounce, no time-driven polling, no shell/HTML/MQTT pipeline, one private HA Store with delayed writes, bounded history, no external JS or font calls. The panel refreshes on a debounced integration event only while open; no continuous client polling. Provider-reported or explicitly confirmed group members are deduplicated using a bounded five-second event batch when the group reports the same track; unknown membership falls back to individual logging. Now Playing updates independently of history logging. Group-event ordering and repeated-track behavior still need live validation. Apple requests use allowlisted HTTPS host, no redirects, bounded response and timeout, and HTML parsing off the event loop. Only administrators can read history or control playback through the panel. External artwork may load when the history is viewed. Performance targets in ROADMAP.md are not benchmarks.

## Controls and troubleshooting
- Select a destination player and optional group. For Move music, select the currently playing individual Echo as source. Individual-to-individual move submits Pause to the source, then Resume music here to the destination; group move sends a request from the source. Alexa/provider support determines whether a queue transfers.
- Group transport prefers native media_player actions on the selected group; an unsupported action falls back to a voice request where possible. Stop all is limited to currently playing visible Echo devices/groups. Last command shows the actual service target, command and submission status, not proof of Alexa playback.
- If a song is not recognized, add the album to narrow the query or enter a custom Alexa command. Inspect Last command rather than assuming catalog availability. The Musixmatch button now searches by artist and title instead of guessing a direct track URL; service access and match results are not guaranteed.
- Remember defaults saves selection and fields without starting playback; playback actions also save them. Changes to visibility are committed with Save settings. The approved [radio DJ wordmark](artwork/icons/03-warm-orange-and-cream/01-radio-wordmark.png) is scheduled to become the default repository and integration artwork in the next release. The installed 0.2.0 artwork is unchanged.

## Testing and releases
Run `python3 -m unittest discover -s tests -v` and `node --check custom_components/foxy_fm/frontend/panel.js`. The release validation workflow is intended to gate tagged releases on unit/syntax/package and HA import checks. Live playback, iOS, group behavior, update retention and migration are acceptance tests, not yet verified. See [roadmap](ROADMAP.md) and [release notes](RELEASE_NOTES.md). Custom-repository Marketplace distribution uses the versioned release tag matching manifest and sidebar, and the release notes are intended for Settings > Updates. Verify actual Marketplace display after publishing; downloading from the default branch is not equivalent to a verified release.

## Documentation and licensing
Update README and release notes with any change to functionality, dependencies, installation, settings, limitations or compatibility; record validated versus pending tests. MIT for new original integration code; third-party dependencies retain their own licenses. [HA Marketplace publishing](https://contributors.home-assistant.io/marketplace/guides/integrations/), [custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/), [Apple Shortcuts JSON requests](https://support.apple.com/guide/shortcuts/apd58d46713f/ios), [Genius](https://genius.com/), [Musixmatch](https://www.musixmatch.com/).

## ⚠️ Disclaimer, Warranty, and Support
This project is independently developed and maintained on a voluntary basis. It is made available to the community in the hope that others will find it useful.

### No Warranty
This software is provided **"as is" and "as available," without warranty of any kind, either express or implied.** No guarantees are made regarding its functionality, reliability, stability, security, compatibility, performance, or continued development. Installation and use of this software are entirely at your own risk.

### User Responsibility
By choosing to install or use this software, you assume responsibility for maintaining, troubleshooting, and recovering your own Home Assistant installation. Users are strongly encouraged to maintain current backups before installing, updating, or modifying this software. To the fullest extent permitted by applicable law, the developer assumes no responsibility or liability for data loss, system instability, configuration changes, service interruptions, incompatibilities, or other damages resulting from installation, use, update, or removal.

### Support and Bug Reporting
Bug reports, feature requests, constructive feedback and contributions are welcomed through GitHub Issues. Support is voluntary and best effort; no response, resolution, timetable, fix, compatibility, continued maintenance or remediation is guaranteed. Users are responsible for independently troubleshooting and recovering affected installations.

— Dan Upshaw
