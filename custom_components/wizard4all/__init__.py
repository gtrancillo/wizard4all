"""Wizard4All: embeds a Wizard4All server (a separate, standalone app) as a sidebar panel and
offers a service that builds deep links to wizards.

The wizard engine lives in the standalone `wizard4all` server. This integration is deliberately thin:
nothing about wizards is implemented inside Home Assistant.
"""
from __future__ import annotations

from urllib.parse import quote, urlencode

import voluptuous as vol
from homeassistant.components import frontend
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import CONF_ICON, CONF_TITLE, CONF_URL, DEFAULT_ICON, DEFAULT_TITLE, DOMAIN, PANEL_PATH

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
SERVICE_GET_URL = "get_url"
GET_URL_SCHEMA = vol.Schema({vol.Required("wizard"): cv.string, vol.Optional("lang"): cv.string})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async def handle_get_url(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("Wizard4All is not configured")
        base = entries[0].data[CONF_URL].rstrip("/")
        params = {"w": call.data["wizard"]}
        if call.data.get("lang"):
            params["lang"] = call.data["lang"]
        return {"url": f"{base}/?{urlencode(params, quote_via=quote)}"}

    hass.services.async_register(DOMAIN, SERVICE_GET_URL, handle_get_url, schema=GET_URL_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    frontend.async_register_built_in_panel(
        hass,
        component_name="iframe",
        sidebar_title=entry.data.get(CONF_TITLE, DEFAULT_TITLE),
        sidebar_icon=entry.data.get(CONF_ICON, DEFAULT_ICON),
        frontend_url_path=PANEL_PATH,
        config={"url": entry.data[CONF_URL].rstrip("/")},
        require_admin=False,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    frontend.async_remove_panel(hass, PANEL_PATH)
    return True
