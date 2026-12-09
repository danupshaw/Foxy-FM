"""Foxy FM setup."""
from homeassistant import config_entries
import voluptuous as vol

class FoxyFMConfigFlow(config_entries.ConfigFlow, domain="foxy_fm"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Foxy FM", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))
