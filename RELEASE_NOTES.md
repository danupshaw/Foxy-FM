# Foxy FM 0.1.0 — first integration test release

- New standalone sidebar music controller with Echo discovery, individual and group playback, volume and transport controls.
- Apple Music URL import and optional Shortcut autoplay using one private local webhook.
- Event-driven playback history, private storage, history import, and track loading without playback.
- Replaces internal MQTT, shell commands and generated HTML with native Python and a lightweight browser panel.
- Settings and history are saved separately from the integration code.
- This is an initial test build. Actual Alexa playback, group behavior, metadata responses, and migration on a live installation still require verification.
- Keep existing Foxy FM packages until migration tests pass. Do not import the old household configuration into a new installation.
