from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import CONF_ICON, CONF_TITLE, CONF_URL, DEFAULT_ICON, DEFAULT_TITLE, DOMAIN


class Wizard4AllConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            if await self._reachable(url):
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=user_input[CONF_TITLE], data={**user_input, CONF_URL: url})
            errors["base"] = "cannot_connect"
        schema = vol.Schema({
            vol.Required(CONF_URL, default="http://localhost:8099"): str,
            vol.Required(CONF_TITLE, default=DEFAULT_TITLE): str,
            vol.Required(CONF_ICON, default=DEFAULT_ICON): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def _reachable(self, url: str) -> bool:
        try:
            session = async_get_clientsession(self.hass)
            async with session.get(f"{url}/healthz", timeout=8) as r:
                return r.status == 200 and (await r.json()).get("ok") is True
        except Exception:  # noqa: BLE001
            return False
