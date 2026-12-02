(() => {
    const hass = document.querySelector("home-assistant")?.hass;
    if (!hass) return;
  
    const echoes = Object.entries(hass.states)
      .filter(([id]) => id.startsWith("media_player.echo"))
      .map(([id]) => id)
      .join(",");
  
    console.log("✅ Echo list:", echoes);
  
    if (!echoes) return;
  
    hass.callService("input_text", "set_value", {
      entity_id: "input_text.echo_list_ui",
      value: echoes,
    });
  })();
  