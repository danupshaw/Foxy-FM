# Foxy FM

Private Home Assistant music launcher and playback history project.

> ⚠️ **Important:** This is an independently maintained community project provided without warranty or guaranteed support. Install and use it at your own risk. Please review the Disclaimer, Warranty, and Support section before proceeding.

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

## Preservation completed — 2026-12-02

The original implementation is preserved at commit [ab281fd](https://github.com/danupshaw/Foxy-FM/commit/ab281fdc354b6e089e65b626f88ea4f539cbc6e0). The completed archival snapshot adds documentation and supplemental exports only; the original implementation is unchanged.

See [preservation-verification.json](exports/preservation-verification.json) for the final read-only comparison against the live installation, including 12 exact source-text matches, four exact generated-file matches, the complete Players dashboard configuration, three extracted shared scripts, five automation blocks, 24 original helper records, nine original dashboard resource records, and both selected Bubble modules. The supplemental record also preserves three additional potentially legacy Echo helpers and the previously omitted Button Card resource registration (27 helper records and ten resource registrations total). Use these records together with the original exports; they are not drop-in shared configuration replacements.

The `archive/original-v1.0.0` branch is reserved for the completed archival snapshot; retain it unchanged. Perform repairs and modernization on `development`. The original commit remains a separate permanent recovery reference. No live HA configuration was altered or runtime tests performed. The Apple Music temporary files and shared `mqtt.yaml` remain outside the HA-MCP file allowlist; Foxy FM's own MQTT definitions are in the archived history package. No exact iOS Shortcut export, original file modes, full HA backup, or installed third-party binaries are claimed. The snapshot includes private listening history and household-specific identifiers; do not publish it without sanitization.

## Standing development requirement: README maintenance

Documentation is part of every change. Update this README (and linked technical documentation as needed) in the same commit whenever code changes affect functionality, architecture, dependencies, build or install steps, hardware, configuration, deployment, compatibility, tests, known issues, or the roadmap. Preserve relevant historical notes, record verified versus untested behavior, link upstream dependencies with versions when known, and never include credentials. Review documentation before any release. The repository should be sufficient to reconstruct the project without prior ChatGPT conversations.

## Recreating the original environment

This is a reproduction guide for the **archived v1.0.0 implementation**, not a claim that the baseline is bug-free. Version numbers below are those reported by the source installation on 2026-12-02 (Marketplace installed versions, which may differ from the loaded version until a restart). Install matching releases where available before attempting upgrades. Do not replace unrelated configuration on an existing HA installation.

### Platform and integrations

| Dependency | Observed version / role | Upstream documentation |
|---|---|---|
| Home Assistant OS / Core | Core 2026.11.3, amd64, Python 3.14.10; config root /config | [Home Assistant](https://www.home-assistant.io/installation/) |
| Marketplace (formerly HACS) | 2026.11.3; installs community dependencies | [HACS](https://www.hacs.xyz/) |
| Alexa Media Player | v5.23.0 installed; Echo media entities, media controls and custom Alexa commands | [alandtse/alexa_media_player](https://github.com/alandtse/alexa_media_player) |
| Mosquitto broker | 7.1.3 observed in source system inventory; MQTT retained fresh-Echo list | [Mosquitto broker app](https://github.com/home-assistant/addons/tree/master/mosquitto), [Mosquitto](https://mosquitto.org/) |
| HA MQTT integration | Loaded; broker connection and MQTT sensor | [MQTT](https://www.home-assistant.io/integrations/mqtt/) |
| HA File integration | Two UI-created file sensors, required by Apple Music parsing | [File](https://www.home-assistant.io/integrations/file/) |
| HA Template / Helpers / Packages | Echo discovery, mappings, select entities, buttons, text, numbers and booleans | [Template](https://www.home-assistant.io/integrations/template/), [Packages](https://www.home-assistant.io/docs/configuration/packages/) |
| HA Shell Command | Invokes local shell scripts and downloads/parses metadata | [Shell command](https://www.home-assistant.io/integrations/shell_command/) |
| HA Webhook triggers | Receives Shortcut selections and URL, history replay inputs and lyrics URL | [Webhook triggers](https://www.home-assistant.io/docs/automation/trigger/#webhook-trigger) |
| HA Python Script | Historical scripts only; no registered actions on the audited installation. Do not assume enabling this will make the archived Python files work | [Python Scripts](https://www.home-assistant.io/integrations/python_script/) |
| HA-MCP / Spook | Development and diagnostics only, not playback runtime dependencies; HA-MCP 9.3.0 | [HA-MCP](https://github.com/homeassistant-ai/ha-mcp), [Spook](https://spook.boo/) |

Amazon account authentication in Alexa Media Player, Echo devices, Amazon-defined multiroom groups, and an Apple Music subscription/account linked as appropriate in the Alexa app are outside this repository. Confirm that voice playback of Apple Music works on your Echos independently before testing Foxy FM. The iPhone Shortcut sends metadata URLs, not audio or AirPlay streams. Internet access to Amazon and Apple Music is required for those functions.

### Dashboard dependencies

Install via Marketplace (formerly HACS) or the respective upstream instructions. Verify resource registrations under dashboard settings; do not blindly duplicate existing resources. See [archived registrations](exports/dashboard-resources.json) and [full dashboard export](exports/dashboard-players.json). Button Card is used by the exported dashboard even though it was omitted from the original filtered resource export.

| Dependency | Installed version / purpose | Upstream |
|---|---|---|
| Mini Media Player | v1.17.0; artwork, transport controls | [kalkih/mini-media-player](https://github.com/kalkih/mini-media-player) |
| Bubble Card | v3.4.3; speaker selectors, control buttons and slider | [Clooos/Bubble-Card](https://github.com/Clooos/Bubble-Card) |
| Card Mod | v4.2.1; card styles and mod-card | [thomasloven/lovelace-card-mod](https://github.com/thomasloven/lovelace-card-mod) |
| Config Template Card | 2.4.0; selected-player entity binding | [iantrich/config-template-card](https://github.com/iantrich/config-template-card) |
| Lovelace Card Templater | 0.0.17; dynamic iframe URLs | [gadgetchnnel/lovelace-card-templater](https://github.com/gadgetchnnel/lovelace-card-templater) |
| Button Card | v7.1.1; additional Players dashboard controls | [custom-cards/button-card](https://github.com/custom-cards/button-card) |
| Custom Brand Icons | registered locally; precise installed version unconfirmed; phu: icons | [elax46/custom-brand-icons](https://github.com/elax46/custom-brand-icons) |
| Hass Hue Icons | v1.2.53 installed and registered; additional icon resource, not proven necessary for Foxy FM alone | [arallsopp/hass-hue-icons](https://github.com/arallsopp/hass-hue-icons) |
| Bubble Card Tools | v1.1.1 installed; related module tooling, not proven a mandatory runtime dependency | [Clooos/Bubble-Card-Tools](https://github.com/Clooos/Bubble-Card-Tools) |
| Genius Lyrics | Marketplace 0.3.1 installed; separately registered local JS bundle labelled v1.0.0 in resource URL; bundle provenance/version not independently established; not directly instantiated in the exported Players view | [robert-alfaro/genius-lyrics](https://github.com/robert-alfaro/genius-lyrics) |
| Playwrite AU SA | Google Fonts stylesheet, weights 100–400; Foxy FM typography | [Google Fonts](https://fonts.google.com/specimen/Playwrite+AU+SA), [stylesheet](https://fonts.googleapis.com/css2?family=Playwrite+AU+SA:wght@100..400&display=swap) |
| Material Design Icons | Built-in mdi: icons; some old names invalid | [MDI](https://pictogrammers.com/library/mdi/) |

Bubble Card explicitly selects module IDs **default** and **font_change**. The original Change Font module v1.2 by Will_Fezz is available at [module discussion #1292](https://github.com/Clooos/Bubble-Card/discussions/1292). The two exact module definitions have been separately archived in [exports/bubble-modules-foxy.yaml](exports/bubble-modules-foxy.yaml). Merge these into the existing /config/www/bubble/bubble-modules.yaml rather than replacing unrelated modules. The archived cards also contain residual settings for icon_container_color, visual_styling_center, subbutton_animations, temperature_colouring and flat_style; these are not listed as selected modules and may be historical leftovers. Preserve them for comparison, not as required modules without testing. See [Bubble Card module discussions](https://github.com/Clooos/Bubble-Card/discussions/categories/share-your-modules). The Genius JS bundle includes Lit library code ([Lit](https://lit.dev/)); preserve its license notices and review upstream licensing before redistribution.

### Shell runtime and external services

These commands must be available in the **Home Assistant Core execution environment**, not merely the SSH/Terminal app container. Their availability/versions have not been verified by executing them. Do not assume a package installed in the SSH app is available to shell_command.

| Dependency | Used by |
|---|---|
| Bash, /usr/bin/env and basic filesystem tools (echo, cat, mv, printf) | Package shell commands and scripts |
| [jq](https://jqlang.org/) | JSON history, deduplication, TSV/Markdown rendering, URI encoding |
| [curl](https://curl.se/) | Download Apple Music page HTML |
| [GNU grep](https://www.gnu.org/software/grep/) with PCRE (-P) | Extract HTML title; not all grep variants support this flag |
| [Python 3](https://www.python.org/) | UTC-to-local display formatting in HTML renderer; standard datetime library only |
| [awk](https://www.gnu.org/software/gawk/) | Trim artist text in HTML renderer |
| [mosquitto_pub](https://mosquitto.org/man/mosquitto_pub-1.html) | Legacy Markdown publisher only; assumes localhost broker, which may be incorrect for HAOS |

The current scanner publishes to MQTT topic `foxy_fm/fresh_echoes/state` and uses retained payloads. The old Markdown publisher uses `foxy_fm/recent_markdown/state`; it is not required for the current HTML iframe pipeline.

External services: [Apple Music](https://music.apple.com/) public share pages and artist search, [Genius](https://genius.com/) song-title lyric links, [Musixmatch](https://www.musixmatch.com/) secondary lyric iframe links, Amazon-provided album artwork and Google Fonts. No separate commercial lyrics API is established by the current Foxy history implementation; URL slugs are generated heuristically, and iframe embedding and scraping may fail if services change. The baseline does not include service credentials or API keys. A browser with JavaScript, Fetch and iframe support is needed.

### Restore/install checklist

1. Take a Home Assistant backup. Set up the listed integrations and link Alexa to the appropriate Apple Music account. In Alexa Media Player, verify devices can play and expose media metadata.
2. Copy the dedicated package, template, shell and web source files to their original paths under /config. Preserve or merge existing files; do not overwrite shared household configuration. Legacy Python files may be archived without enabling the integration. The shell commands explicitly invoke bash; verify readability and runtime utilities. Create /config/packages/apple_music_shortcut/ and /config/www/foxy_fm/ if absent. For a fresh installation use an empty JSON array in playback_history.json instead of importing another household's listening history.
3. The original configuration uses the following include structure. Merge with existing top-level keys; do not duplicate them:

```yaml
homeassistant:
  packages: !include_dir_merge_named packages/
  allowlist_external_dirs:
    - /config/packages/apple_music_shortcut
    - /config/www/bubble
    - /config/www
template: !include_dir_merge_list templates/
script: !include_dir_merge_named scripts/
```

   The last two allowlist paths are the original setup; use the narrowest directories needed. These are HA file-integration permissions, not HA-MCP permissions. Packages have named outer keys. Preserve the package loader semantics.
4. Recreate required UI helpers using [exports/ui-helpers.json](exports/ui-helpers.json) for entity IDs, types and limits. Do not recreate helpers already defined in YAML packages. Current selectors are **select.echo_entity_picker** and **select.echo_group_picker**, not the older input_select.echo_entity_picker. Make sure the original input_text backing helpers exist. Review helper max lengths against the target Core release. The Apple Music URL helper must accept the full shared URL.
5. Recreate the two File integration sensors through Settings > Devices & services > Add integration > File, selecting the sensor option. Create their files first if required, add the above allowlist and restart before configuring. Verify entity IDs match exactly:

   | Entity ID | File |
   |---|---|
   | sensor.apple_music_metadata_raw | /config/packages/apple_music_shortcut/apple_music_parsed.txt |
   | sensor.apple_music_url | /config/packages/apple_music_shortcut/apple_music_url.txt |

   These are live UI-configured sensors, not defined by the archived package. The File integration reads the last line. The script refreshes both with homeassistant.update_entity before parsing. The exact original config-entry internals were not exposed; the entity states and file-entry titles were verified. No file value template is inferred beyond plain-text reading.
6. Adapt templates/echo_friendly_maps.yaml to your own Amazon groups and entity IDs. Echo discovery currently matches media_player.echo* (individual devices exclude _group); group discovery uses media_player.echo_group*. Match those conventions or adapt the filters. The original hard-coded group map may contain deleted entities. Verify both selects have valid options and choose a real individual Echo even when using groups, because the launcher routes commands through an individual target.
7. Install frontend dependencies, restore the selected Bubble modules, register local JS and font resources, and import the Players dashboard through its raw configuration editor (JSON is valid YAML). Adapt unrelated player cards and household-specific entity references. The exports/shared files are reference extracts; merge only needed definitions, not entire files. Avoid importing obsolete experiments just to reproduce their errors.
8. Check configuration and reload/restart as appropriate. Verify all required entities and shell actions. Test manual playback first, then the Shortcut with autoplay disabled, then actual playback and group volume. Verify playback history and lyrics separately. The archived release has known failures: do not treat unsuccessful tests as proof that dependency installation is wrong.

## Apple Music iOS Shortcut — recreate from scratch

The exact original .shortcut/iCloud share file was not available, so this is a **reconstructed compatible Shortcut** based on the original project discussions and the committed backend in [packages/apple_music_shortcut.yaml](packages/apple_music_shortcut.yaml). No iPhone execution test was performed during this documentation update.

### Prerequisites

- Apple Music and Apple's Shortcuts app on iPhone. Home Assistant must be reachable from the phone on a trusted local network or VPN. Use your own base URL; for example `http://homeassistant.local:8123` on your LAN or your internal HTTPS address.
- Enable Apple Music Auto-Sync in Foxy FM (input_boolean.apple_music_autosync_foxy_fm). Leave autoplay off while testing.
- In HA, look at select.echo_entity_picker and select.echo_group_picker in the entity/state UI. Copy their exact **friendly-name options**, not entity IDs. Use the literal lowercase group option `none` for individual-speaker playback. Ensure one individual Echo is selected even for a group.
- The existing webhooks take JSON and do not require an Authorization header or long-lived HA access token. They are capability-like URLs: keep them private, use the local network/VPN, and do not expose them to the open internet. If you change webhook IDs, update the Shortcut and all matching automations together.

### Build the Shortcut

In Shortcuts, tap +, name the shortcut **Foxy FM**, open its Details, turn on **Show in Share Sheet** and restrict accepted input to **URLs** (also Text if needed by your Apple Music version). In the editor, the received item is the magic variable **Shortcut Input**.

Add these actions in order:

| # | Shortcut action | Settings |
|---|---|---|
| 1 | Get URLs from Input | Input = Shortcut Input. |
| 2 | Get Item from List | First item from the URL list. |
| 3 | Set Variable | Name: Music URL; value = first URL. Keep the whole original URL, including ?i= and any other query parameters. |
| 4 | List | Enter exact friendly names from select.echo_entity_picker, one per item. |
| 5 | Choose from List | Prompt: Choose an Echo. Select Multiple = off. |
| 6 | Set Variable | Name: Echo Target; value = chosen item. |
| 7 | List | Enter none, then exact friendly names from select.echo_group_picker. |
| 8 | Choose from List | Prompt: Choose a speaker group (none for individual playback). Select Multiple = off. |
| 9 | Set Variable | Name: Echo Group; value = chosen item. |
| 10 | Ask for Input | Prompt: Volume (0–100%); type Number; suggested default 30. |
| 11 | Set Variable | Name: Volume; value = provided number. Use an If check to stop the Shortcut for values below 0 or above 100. |
| 12 | URL | Your HA base URL followed by /api/webhook/echo_target. |
| 13 | Get Contents of URL | URL from step 12; method POST; Request Body JSON; enter fields below. |
| 14 | Wait | Suggested 1 second to allow the first webhook's helper writes to settle. This is a conservative reproduction aid, not an atomic completion guarantee. |
| 15 | URL | Your HA base URL followed by /api/webhook/foxy_fm_apple_music_url. |
| 16 | Get Contents of URL | URL from step 15; method POST; Request Body JSON; enter url = Music URL magic variable as Text. |
| 17 | Show Notification | Optional: “Sent to Foxy FM”. Indicates submission, not confirmed playback. |

For step 13, add three JSON fields in Get Contents of URL (expand the action, change Method to POST, select JSON). Set each value using the named magic variable, not the literal words Echo Target/Echo Group/Volume.

| JSON key | Type | Variable |
|---|---|---|
| ams_echo_target | Text | Echo Target |
| ams_echo_group_target | Text | Echo Group |
| ams_echo_volume_target | Number | Volume |

Example wire payload (replace sample speaker names with your actual options):

```json
{
  "ams_echo_target": "Bedroom Echo",
  "ams_echo_group_target": "none",
  "ams_echo_volume_target": 30
}
```

For step 16, send a JSON Text field named `url` with the Music URL variable:

```json
{
  "url": "https://music.apple.com/us/album/banana-pancakes/1440857781?i=1440857795"
}
```

**Do not URL-encode the complete Apple Music link before putting it into the JSON field.** In particular, converting the query delimiters to %3F and %3D can prevent Apple from identifying the selected track. JSON serialization handles the string itself. Encoding a URL component is different from encoding a complete URL. The earlier project encountered this exact issue.

The selections must be sent first: the URL webhook is used to start parsing and to synchronize the AMS helper values into Foxy FM. This reconstruction uses fixed choices in the Shortcut; update them if you rename or add speakers/groups. A dynamic list fetch would require a separately designed authenticated API or other safe discovery mechanism and is not part of the archived implementation.

### Use and verify

1. Open Apple Music, choose a song, album, playlist or artist, tap the ellipsis, then Share. Select Foxy FM from the share sheet. On first run, permit the Shortcut to connect to the HA host when prompted.
2. Select an Echo, a group or none, and a volume. The Shortcut makes the two POST requests in order.
3. In HA verify input_text.ams_echo_target, input_text.ams_echo_group_target and input_number.ams_echo_volume_target update. Then verify input_text.apple_music_url contains the original URL, sensor.apple_music_metadata_raw shows the page title, and the Apple Music/Foxy FM metadata helpers populate. Check the two selector states and music_volume.
4. Test song, album, playlist and artist sharing individually with autoplay off. Confirm song and artist are correct before enabling autoplay. For a clean test choose a different URL; the baseline parsing automation triggers on a change in the URL helper and may not rerun for identical URLs.
5. Enable autoplay (input_boolean.foxy_fm_autoplay_enabled) only after metadata and target selection work. The parser presses input_button.auto_play_music_after_parsing, and a separate automation conditionally presses input_button.play_music_trigger.

### Known baseline issues to account for

- The source defines **two automations with the same URL webhook ID**: Apple Music URL from Shortcut and Foxy FM – Sync AMS Inputs After Apple Music Webhook. Check both traces and whether both automations register/execute on your Core version. A successful HTTP response alone does not establish that both ran. Do not silently change the original code during baseline recreation; fix the webhook contract in the development branch.
- The source uses fixed delays during target sync and HTML parsing. It has no end-to-end playback acknowledgement and can parse stale data on failures. Use real HA state/trace checks.
- The metadata scraper downloads HTML via curl, extracts the title with grep and recognizes English title patterns. Changes in Apple's markup/localization, HTML entities, redirects or shell quoting may cause failures. Treat user-provided URLs as untrusted; the original shell interpolation is not hardened. Do not expose these webhooks publicly.
- If Apple Music is already sharing a percent-encoded URL, preserve legitimate existing encoding; do not blindly decode or double-encode it. If no URL is received, verify the Share Sheet input types and use a temporary Show Result action to inspect the URL.

Apple's reference guides: [Shortcut input types](https://support.apple.com/guide/shortcuts/input-types-apd7644168e1/ios), [Get Contents of URL and JSON request bodies](https://support.apple.com/guide/shortcuts/apd58d46713f/ios). Home Assistant File sensor and webhook behavior: see upstream documentation linked above.

## Marketplace update notes

For a Marketplace update, open **Settings → Updates** in Home Assistant and select the pending update. The release summary gives the new version, what changed, and any steps you need to take. Each future Marketplace release will include the same versioned summary in this README.

## ⚠️ Disclaimer, Warranty, and Support

This project is independently developed and maintained on a voluntary basis. It is made available to the community in the hope that others will find it useful.

### No Warranty

This software is provided **"as is" and "as available," without warranty of any kind, either express or implied.** No guarantees are made regarding its functionality, reliability, stability, security, compatibility, performance, or continued development.

Installation and use of this software are entirely at your own risk.

### User Responsibility

By choosing to install or use this software, you assume responsibility for maintaining, troubleshooting, and recovering your own Home Assistant installation.

Users are strongly encouraged to maintain current backups before installing, updating, or modifying this software.

To the fullest extent permitted by applicable law, the developer assumes no responsibility or liability for data loss, system instability, configuration changes, service interruptions, incompatibilities, or other damages resulting from the installation, use, update, or removal of this software.

### Support and Bug Reporting

Bug reports, feature requests, constructive feedback, and community contributions are welcomed and encouraged. Please submit these through the repository's GitHub Issues section.

While I genuinely want to help users resolve problems and improve the software, my availability to provide support is limited by my professional and personal commitments.

Support is provided on a voluntary, best-effort basis. No guarantee is made regarding:

- Responses to reported issues or support requests.
- Timelines for investigating or resolving problems.
- Availability of bug fixes or software updates.
- Compatibility with future Home Assistant releases.
- Continued maintenance or development.
- The ability to repair or restore affected Home Assistant installations.

Users should be prepared to independently troubleshoot and resolve problems that may arise.

I appreciate your understanding, patience, and willingness to contribute to making this project better for everyone.

— Dan Upshaw

## Original README

# Foxy-FM
Home Assistant dashboard and integration that allows for the control of music on echo devices through Home Assistant by typing in song information and automatically sending it to an echo or echo groups. The Alexa media player text to speech function.

