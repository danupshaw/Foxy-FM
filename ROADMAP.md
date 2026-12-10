# Foxy FM roadmap

## 0.1.0 — initial integration
- Standalone config entry, sidebar, authenticated administrator API, local-only generated webhook.
- Registry-based Alexa Media Player discovery, explicit group names/members, playback controls, history and safe legacy import.
- No additional Python requirements, shell processes, MQTT, recurring polls, external frontend library or generated HTML.
- Native private storage, bounded 500 records, coalesced writes, no public history endpoint.

## Distribution policy (all versions)
- Publish numbered GitHub releases for installation and updates via Marketplace's custom repository URL. Do not submit Foxy FM to the searchable/default Marketplace catalog or initiate public catalog discovery/listing until the maintainer explicitly approves that change.
- Keep original YAML installation and household data separate from public integration code. Never include private listening history, household names, credentials, or private webhook URLs in release artifacts.

## 0.2.2 — group commands and player layout

- Verify short transport commands on active groups and group playback with both available word orders.
- Retest difficult individual and group track requests with the exact provider name Alexa recognizes.
- Verify the original Mini Media Player layout with the optional resource installed and built-in player controls without it.

## 0.2.1 — playback controls and device selection

- Verify the sidebar, integration artwork, history track loading, destination selection, and Players controls on desktop and mobile.
- Retest group Stop on an active Alexa speaker group, moves to individual Echos and groups, and playback of a track that resolves when spoken to Alexa.
- Check that an update from 0.2.0 retains playback history, player selection, and Shortcut settings.

## 0.2.0 — automatic discovery, player selection, live compatibility and migration

### First-install feedback — implementation in 0.2.0; live retest pending (2026-12-09)
- Restore the richness and polish of the original Foxy FM dashboard rather than treating the minimal 0.1.0 panel as the target design. Review the private Foxy FM OG dashboard export and original functionality, then use them as the visual and functional benchmark for the next update: preserve the original layout intent, control depth, now-playing displays, artwork, history and lyrics experience where practical, and integrate the new media-player settings. Modernize rather than simplify away established functionality; document any unavoidable differences. Keep the interface responsive and lightweight, without unnecessary polling or dependencies.
- Approved default artwork (2026-12-09): [01-radio-wordmark.png](artwork/icons/03-warm-orange-and-cream/01-radio-wordmark.png), warm orange and cream radio DJ wordmark. In the next authorized integration release, use this exact artwork as the primary repository and integration branding, including supported Marketplace assets. Retain all alternative artwork. Derive optimized sizes from the approved source without redesigning it; verify legibility at small sizes and keep the sidebar fox icon compatible with Home Assistant. Repository social-preview and Marketplace branding capabilities must be verified separately.
- Replace the sidebar music-note icon with a recognizable fox icon; verify support in the Home Assistant frontend and appearance at sidebar scale. Keep the sidebar icon distinct from the full branded artwork if the frontend requires a supported icon identifier.
- Feedback only: implement these items in the next authorized build, not as an immediate code change or release.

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

### 0.2.0 follow-up verification
- Verify group stop, previous/next, individual transfer, friendly names across restart, immediate Now Playing even when history is disabled, Musixmatch search and difficult song matching. Verify visibility, automatic discovery, and native non-Alexa controls. Confirm settings/history persistence through upgrade.
- Compare original dashboard side by side; remaining visual parity, inline lyrics and polished branding are still open. The radio DJ wordmark is included in 0.2.1. No catalog submission.
- Keep privacy remediation as the next priority after functioning-version verification; no historical rewrite in this release.

## Priority milestone — public repository privacy cleanup (immediately after first functioning integration)
- Begin as soon as a functioning Foxy FM integration is verified on a live Home Assistant installation; do not defer until 1.0.0 or the later optimization milestones.
- Verify the private Foxy FM OG archive and all original files, history exports, documentation and legacy repair artifacts remain intact; preserve any additional required provenance privately before changing public references.
- Inventory all public branches, tags, release assets, commit ancestry and other reachable references for legacy household configuration, listening history and webhook identifiers. Prepare a clean public integration-only history and a controlled cutover with a tested recovery path, protecting the functioning integration, settings, history and Marketplace custom-repository update path.
- Coordinate any required destructive Git history rewrite, branch/tag removal, release replacement and GitHub cached-reference cleanup with the maintainer before execution. Verify the sanitized public repository and release artifacts, and retest installation/update detection from the same custom repository URL. Request GitHub support cleanup where applicable; external clones, forks or cached copies may remain beyond our control. Rotate any exposed active webhook identifiers or credentials as appropriate, coordinating legacy migration.
- Treat the historical public exposure as unresolved until remediation and verification are completed. No privacy-related history rewrite is authorized by this roadmap entry alone. In the interim, avoid further publication of private data and consider temporarily restricting public access if feasible.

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
