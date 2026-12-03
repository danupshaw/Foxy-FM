# Repair 01 — retire obsolete Echo discovery

Status: prepared in GitHub; NOT deployed or live-tested.

## Evidence (2026-12-03)

- Read-only HA searches for the five old automation/script identifiers returned no external automation, script, scene or helper consumers. All-storage-dashboard card searches returned zero matches, no truncation. Config searches are not proof that inaccessible config-entry data, dynamic references or external clients contain no dependencies.
- Reviewed configuration.yaml, automations.yaml, scenes.yaml, all four package YAML files, both files under scripts/, templates/templates.yaml and www/echo_list_updater.js. Only the three legacy script definitions were found. Root scripts.yaml does not exist.
- automation.update_echo_entity_list is unavailable and restored; config ID update_echo_list. HA's automation config API cannot find its definition. The missing script.echo_music_launcher_update_echo_list_script no longer exists. Do not recreate the old automation. No registry deletion is part of this patch.
- script.update_echo_picker invokes missing python_script.append_to_list. script.update_echo_list_script invokes missing python_script.update_echo_sync. script.update_echo_media_entities last ran in May 2025 and has no detected caller.
- Current sensor.echo_media_list is ready; select.echo_entity_picker is operational with 12 options. Current package definitions do not depend on these scripts.

## Deployment

1. Back up the live /config/scripts/scripts.yaml, for example to a location outside the loaded scripts/ directory. Verify the original three blocks still match the diff.
2. Apply retire-legacy-echo-discovery.patch to /config/scripts/scripts.yaml (or remove the three exact top-level definitions in a file editor). Keep fade_card_out, fade_card_in, clear_entity_search_inputs and any unrelated changes. Do not overwrite the shared file with an archive extract. The original legacy Python files and helpers remain intact.
3. Use Home Assistant Tools > YAML > Check configuration. If successful, reload Scripts only. Do not restart or remove registry entries yet.
4. Verify the current Echo picker options, media list and group selector still work; test manual playback on a chosen Echo with user approval. Recheck Spook. Old registry entries or repair notices may persist until HA refreshes them.
5. After live verification, separately assess the orphan automation and any restored script entries in Settings > Devices & services > Entities. Delete only confirmed orphan registry entries, with an appropriate backup and explicit approval; no need to edit .storage or recreate removed YAML.

Rollback: restore the backed-up shared scripts file, check configuration and reload Scripts. Original source commit ab281fd and archive/original-v1.0.0 remain unchanged. No live repair completed by this commit.
