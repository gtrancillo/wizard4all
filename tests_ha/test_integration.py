from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.wizard4all import build_url
from custom_components.wizard4all.const import DOMAIN

REACH = "custom_components.wizard4all.config_flow.Wizard4AllConfigFlow._reachable"


async def test_flow_ingress(hass: HomeAssistant):
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert r["type"] is FlowResultType.FORM and r["step_id"] == "user"
    with patch(REACH, return_value=True):
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {"url": "http://10.0.0.5:8099/", "mode": "ingress"})
    assert r["step_id"] == "ingress"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"panel": "/w4a/"})
    assert r["type"] is FlowResultType.CREATE_ENTRY
    assert r["data"] == {"url": "http://10.0.0.5:8099", "mode": "ingress", "panel": "w4a"}
    await hass.async_block_till_done()
    assert "wizard4all" not in hass.data.get("frontend_panels", {})      # ingress mode adds no panel of its own


async def test_flow_iframe_and_unreachable(hass: HomeAssistant):
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with patch(REACH, return_value=False):
        r2 = await hass.config_entries.flow.async_configure(r["flow_id"], {"url": "http://nope:1", "mode": "iframe"})
    assert r2["errors"] == {"base": "cannot_connect"}
    with patch(REACH, return_value=True):
        r2 = await hass.config_entries.flow.async_configure(r["flow_id"], {"url": "https://w.example.com", "mode": "iframe"})
    assert r2["step_id"] == "iframe"
    r2 = await hass.config_entries.flow.async_configure(r["flow_id"], {"title": "Wizards", "icon": "mdi:wizard-hat"})
    assert r2["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert "wizard4all" in hass.data["frontend_panels"]
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "wizard4all" not in hass.data["frontend_panels"]


def test_build_url():
    ing = {"url": "http://x:8099", "mode": "ingress", "panel": "w4a"}
    assert build_url(ing, "ropa", "es") == "/w4a?index=%2F%3Fw%3Dropa%26lang%3Des"
    assert build_url(ing, "ropa", None, "https://ha.example.com/") == "https://ha.example.com/w4a?index=%2F%3Fw%3Dropa"
    assert build_url({"url": "https://w.example.com/"}, "a b") == "https://w.example.com/?w=a%20b"   # old entries: iframe


@pytest.mark.parametrize("absolute,expected", [(False, "/w4a?index=%2F%3Fw%3Dpizza"),
                                                (True, "https://ha.example.com/w4a?index=%2F%3Fw%3Dpizza")])
async def test_get_url_service(hass: HomeAssistant, absolute, expected):
    await async_setup_component(hass, "homeassistant", {})
    hass.config.external_url = "https://ha.example.com"
    MockConfigEntry(domain=DOMAIN, data={"url": "http://x:8099", "mode": "ingress", "panel": "w4a"}).add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    r = await hass.services.async_call(DOMAIN, "get_url", {"wizard": "pizza", "absolute": absolute},
                                       blocking=True, return_response=True)
    assert r == {"url": expected}
