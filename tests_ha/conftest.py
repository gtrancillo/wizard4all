"""Tests of the Home Assistant integration (custom_components/wizard4all), run against a real Home Assistant core.
Install: pip install pytest-homeassistant-custom-component ; run: pytest tests_ha"""
import pytest

pytest_plugins = "pytest_homeassistant_custom_component"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield
