"""Wizard4All: links Home Assistant with a Wizard4All server (a separate, standalone app).

Two ways to show the server inside Home Assistant:

* ``ingress`` (recommended): the server is proxied by a `hass_ingress <https://github.com/lovelylain/hass_ingress>`_
  panel. Only people logged in to Home Assistant reach it and no second tunnel/port is exposed. This integration
  adds no panel of its own; ``wizard4all.get_url`` returns links that open a wizard inside that panel.
* ``iframe``: this integration adds a sidebar panel that embeds the server URL; the browser (and the phone, outside
  home too) must reach that URL by itself.

The wizard engine lives in the standalone server: nothing about wizards is implemented inside Home Assistant.
"""
from __future__ import annotations

from urllib.parse import quote, urlencode

import voluptuous as vol
from homeassistant.components import frontend
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.typing import ConfigType

from .const import (CONF_ICON, CONF_MODE, CONF_PANEL, CONF_TITLE, CONF_URL, DEFAULT_ICON, DEFAULT_PANEL,
                    DEFAULT_TITLE, DOMAIN, MODE_IFRAME, MODE_INGRESS, PANEL_PATH)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
SERVICE_GET_URL = "get_url"
GET_URL_SCHEMA = vol.Schema({
    vol.Required("wizard"): cv.string,
    vol.Optional("lang"): cv.string,
    vol.Optional("absolute", default=False): cv.boolean,
})


def build_url(data: dict, wizard: str, lang: str | None = None, external_base: str | None = None) -> str:
    """Link that opens `wizard`. Ingress mode: `/<panel>?index=/?w=<wizard>` (the panel loads that page of the
    server, after Home Assistant's login); iframe mode: `<server url>/?w=<wizard>`."""
    params = {"w": wizard}
    if lang:
        params["lang"] = lang
    query = urlencode(params, quote_via=quote)
    if data.get(CONF_MODE, MODE_IFRAME) == MODE_INGRESS:
        panel = data.get(CONF_PANEL) or DEFAULT_PANEL
        path = f"/{panel}?index={quote('/?' + query, safe='')}"
        return (external_base.rstrip("/") + path) if external_base else path
    return f"{data[CONF_URL].rstrip('/')}/?{query}"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async def handle_get_url(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("Wizard4All is not configured")
        data = entries[0].data
        base = None
        if call.data["absolute"] and data.get(CONF_MODE) == MODE_INGRESS:
            try:
                base = get_url(hass, prefer_external=True)
            except NoURLAvailableError as e:
                raise ServiceValidationError("Home Assistant has no URL configured (Settings → System → Network)") from e
        return {"url": build_url(data, call.data["wizard"], call.data.get("lang"), base)}

    hass.services.async_register(DOMAIN, SERVICE_GET_URL, handle_get_url, schema=GET_URL_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if entry.data.get(CONF_MODE, MODE_IFRAME) == MODE_IFRAME:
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
    if entry.data.get(CONF_MODE, MODE_IFRAME) == MODE_IFRAME:
        frontend.async_remove_panel(hass, PANEL_PATH)
    return True
