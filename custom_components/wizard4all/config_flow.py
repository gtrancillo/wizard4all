from __future__ import annotations

import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig, SelectSelectorMode

from .const import (CONF_ICON, CONF_MODE, CONF_PANEL, CONF_TITLE, CONF_URL, DEFAULT_ICON, DEFAULT_PANEL,
                    DEFAULT_TITLE, DOMAIN, MODE_IFRAME, MODE_INGRESS)


class Wizard4AllConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Step 1: server URL (as Home Assistant reaches it) + how it is shown. Step 2: panel details."""
    VERSION = 1

    def __init__(self) -> None:
        self._data: dict = {}

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            if await self._reachable(url):
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                self._data = {CONF_URL: url, CONF_MODE: user_input[CONF_MODE]}
                return await (self.async_step_ingress() if user_input[CONF_MODE] == MODE_INGRESS
                              else self.async_step_iframe())
            errors["base"] = "cannot_connect"
        schema = vol.Schema({
            vol.Required(CONF_URL, default="http://localhost:8099"): str,
            vol.Required(CONF_MODE, default=MODE_INGRESS): SelectSelector(SelectSelectorConfig(
                options=[MODE_INGRESS, MODE_IFRAME], mode=SelectSelectorMode.LIST, translation_key=CONF_MODE)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_ingress(self, user_input=None):
        if user_input is not None:
            panel = user_input[CONF_PANEL].strip().strip("/")
            return self.async_create_entry(title=f"Wizard4All (/{panel})", data={**self._data, CONF_PANEL: panel})
        return self.async_show_form(step_id="ingress", data_schema=vol.Schema({
            vol.Required(CONF_PANEL, default=DEFAULT_PANEL): str}))

    async def async_step_iframe(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title=user_input[CONF_TITLE], data={**self._data, **user_input})
        return self.async_show_form(step_id="iframe", data_schema=vol.Schema({
            vol.Required(CONF_TITLE, default=DEFAULT_TITLE): str,
            vol.Required(CONF_ICON, default=DEFAULT_ICON): str,
        }))

    async def _reachable(self, url: str) -> bool:
        try:
            session = async_get_clientsession(self.hass)
            async with session.get(f"{url}/healthz", timeout=aiohttp.ClientTimeout(total=8)) as r:
                return r.status == 200 and (await r.json()).get("ok") is True
        except Exception:  # noqa: BLE001
            return False
