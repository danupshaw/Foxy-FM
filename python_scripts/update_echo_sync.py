echoes = []

for entity_id in hass.states.entity_ids("media_player"):
    if "echo" in entity_id:
        echoes.append(entity_id)

echo_string = ",".join(echoes)

hass.services.call(
    "input_text",
    "set_value",
    {
        "entity_id": "input_text.echo_entity_list",
        "value": str(echo_string)
    },
    True  # blocking
)
