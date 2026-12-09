# Foxy FM roadmap

## 0.1.0 — initial integration
- Standalone config entry, sidebar, authenticated administrator API, local-only generated webhook.
- Registry-based Alexa Media Player discovery, explicit group names/members, playback controls, history and safe legacy import.
- No additional Python requirements, shell processes, MQTT, recurring polls, external frontend library or generated HTML.
- Native private storage, bounded 500 records, coalesced writes, no public history endpoint.

## Distribution policy (all versions)
- Publish numbered GitHub releases for installation and updates via Marketplace's custom repository URL. Do not submit Foxy FM to the searchable/default Marketplace catalog or initiate public catalog discovery/listing until the maintainer explicitly approves that change.
- Keep original YAML installation and household data separate from public integration code. Never include private listening history, household names, credentials, or private webhook URLs in release artifacts.

## 0.2.0 — automatic discovery, player selection, live compatibility and migration
- Automatically discover new Alexa Media Player Echo entities and groups when the upstream integration exposes them in Home Assistant. Use registry platform/device identifiers and supported capabilities or group metadata, not a required Alexa display-name prefix, suffix, HA entity ID naming convention, or static household device list. Preserve optional user aliases only for display or Alexa command routing, not discovery. When provider metadata cannot reliably identify a group, offer explicit classification/membership in Settings without requiring a rename.
- Subscribe to relevant entity registry changes, coalesce bursts, and handle newly added, renamed, removed, disabled, unavailable and reconnected players without restarting Foxy FM or recurring scans. Keep stable registry identity for preferences where supported; verify the upstream Alexa integration has discovered a newly added device before treating absence as a Foxy FM defect.
- Add a dedicated Settings > Media players panel with automatically populated Echo devices, Echo groups and other available Home Assistant media players. Provide individual show/hide selection for the main control panel, search, integration/type labels, and bulk visibility controls. Hidden players remain discoverable in Settings; persist selections across restart/update. Provide a preference for automatically showing newly discovered Echos versus reviewing them in Settings first; other media players are opt-in by default. Visibility and history logging are distinct preferences; hiding a player must not silently delete history or alter its actual playback.
- Support standard HA media-player transport/volume controls according to each device's supported features. Restrict Alexa voice commands, Apple Music relay and Amazon group commands to compatible Alexa Media Player targets; do not assume every media player can play Apple Music or supports group/move operations. Clearly identify unavailable or unsupported controls. Define and test stop-all scope to prevent commands reaching hidden/unselected non-Alexa players by surprise.
- Verify automatic discovery for arbitrarily named Echos, new devices appearing while Foxy FM is open, renamed devices retaining preferences, group recognition without naming rules, and selectable non-Alexa players. Keep discovery and visibility inventory cached, use targeted listeners and refresh only on actual relevant registry/state changes.
- Verify Core setup, sidebar, permissions, unload/reload, actual Amazon device and group commands and all playback controls.
- Test all four Apple Music share types, HTML markup variants, repeat shares, failure responses, raw URL preservation, volume, autoplay; improve structured metadata and consider official public catalog lookup.
- Confirm group membership from supported Alexa metadata where available; deduplicate in either arrival order, retain independent simultaneous playback, avoid pause/resume and startup false logs.
- Import and compare old history; verify restart/update retention; document cutover and remove obsolete scripts, helpers, repair notices and public www runtime files only after backup and user approval.
- Improve inline lyrics viewing where providers allow embedding, with safe external-link fallback. Restore distinctive Foxy visual styling and selected-player live status.

## 0.3.0 — performance and code quality
- Measure setup/reload time, event handling latency, request latency, memory and storage on the target system; compare old and new with actual results.
- Targets (not measured): zero idle polling, zero idle shell/MQTT activity, no full registry scan on track events, bounded history, no duplicate listeners after reload, local processing p95 under 10 ms for an ordinary playback event, initial panel under 100 KB excluding Home Assistant and remote artwork.
- Coalesce concurrent group events and updates; improve event filtering and UI diffing; avoid full DOM rebuild on unrelated HA state changes.
- Profile before optimizing; consolidate repeated logic, remove dead code, review every dependency and use async network I/O. Measure large device/history fixtures and stress lifecycle. No added services or periodic refresh without demonstrated need.
- Add structured regression and security tests, safe rate limits, failure recovery, storage migrations, and release gate checks.

## 0.4.0 — usability
- Friendly guided group/member editor instead of JSON, customizable light/dark themes, polished responsive playback and history, current track controls, filters, diagnostics, accessible touch and keyboard interaction.
- Shortcut discovery and volume presets, optional metadata preview, Android share workflow, export/import history, per-device logging preferences.
- Keep new features opt-in and avoid background processing when disabled.

## 1.0.0 — stable release
- All original feature requirements verified or documented with agreed alternatives; no unresolved critical regressions.
- Verified Marketplace release and Settings update summary, version consistency, persistent settings/history, tested rollback and migration.
- README and dependency references updated in the same commit as behavior changes.
