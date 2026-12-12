"""Browser tests for the no-code editor (skipped when Playwright/Chromium are not available)."""
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "data"


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    env = {**os.environ, "WIZARD4ALL_DATA": str(tmp_path_factory.mktemp("data")), "WIZARD4ALL_SEED": str(EXAMPLES), "WIZARD4ALL_PORT": str(port)}
    proc = subprocess.Popen([sys.executable, "-m", "wizard4all", "serve"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            urllib.request.urlopen(url + "/healthz", timeout=1); break
        except Exception:
            time.sleep(0.2)
    yield url
    proc.terminate(); proc.wait(5)


@pytest.fixture()
def page(base):
    with pw.sync_playwright() as p:
        try:
            br = p.chromium.launch()
        except Exception as e:  # browser not installed
            pytest.skip(f"chromium unavailable: {e}")
        pg = br.new_page(viewport={"width": 1300, "height": 800})
        pg.goto(base + "/editor?id=pizza"); pg.wait_for_selector("#pv .card"); pg.wait_for_timeout(500)
        yield pg
        br.close()


def test_preview_follows_the_step_being_edited(page):
    assert page.inner_text("#pv h2") == "Your pizza"
    # step 3 is conditional (only with delivery): it must be visible without clicking through the wizard
    page.locator('#tab-b input[data-p="steps.2.fields.0.label.en"]').focus(); page.wait_for_timeout(700)
    assert page.inner_text("#pv h2") == "Where should we deliver?"
    assert page.locator('#pv label:has-text("Address")').count() == 1


def test_preview_updates_when_default_changes(page):
    assert page.inner_text("#pv .chip.on") == "Medium"
    page.locator('#tab-b input[data-p="steps.0.fields.0.default"]').fill("large"); page.wait_for_timeout(700)
    assert page.inner_text("#pv .chip.on") == "Large"


def test_errors_are_shown_inside_the_preview_and_it_recovers(page):
    page.locator('#tab-b input[data-p="steps.2.fields.0.pattern"]').fill("[0-9"); page.wait_for_timeout(700)
    assert page.is_visible("#perrs") and "pattern" in page.inner_text("#perrs")
    page.locator('#tab-b input[data-p="steps.2.fields.0.pattern"]').fill(""); page.wait_for_timeout(700)
    assert not page.is_visible("#perrs")


def test_preview_stays_in_view_while_scrolling(page):
    page.evaluate("window.scrollTo(0, 1500)"); page.wait_for_timeout(200)
    assert 0 <= page.evaluate("document.querySelector('#preview').getBoundingClientRect().top") < 120


def test_icons_are_svg_not_emoji(page):
    assert page.locator("#del svg").count() == 1
    assert page.locator('#tab-b [data-act="rm"] svg').count() > 0


# ---------------------------------------------------------------- inside Home Assistant panels (same-origin iframe)
@pytest.fixture()
def ha(base):
    """A fake Home Assistant at http://ha.test: panel pages hold an iframe whose /api/(hassio_)ingress/tok/… requests
    are passed to the real server, like Supervisor's ingress and hass_ingress do. Returns (page, settings):
    settings["tail"] is the server page the panel's iframe loads (default: the wizard list)."""
    with pw.sync_playwright() as p:
        try:
            br = p.chromium.launch()
        except Exception as e:
            pytest.skip(f"chromium unavailable: {e}")
        pg = br.new_page(viewport={"width": 1300, "height": 800})
        frames = {"/0bae2000_wizard4all": "/api/hassio_ingress/tok/", "/w4a": "/api/ingress/tok/"}
        settings = {"tail": ""}

        def handle(route):
            url = route.request.url[len("http://ha.test"):]
            path = url.split("?")[0]
            for prefix in ("/api/hassio_ingress/tok/", "/api/ingress/tok/"):
                if path.startswith(prefix):
                    r = route.fetch(url=base + "/" + url[len(prefix):])
                    return route.fulfill(response=r)
            src = frames[path] + settings["tail"]
            route.fulfill(content_type="text/html", body=f'<html><body style="margin:0"><iframe id="f" src="{src}" style="width:100%;height:780px;border:0"></iframe></body></html>')
        pg.route("http://ha.test/**", handle)
        yield pg, settings
        br.close()


def test_addon_panel_link_opens_the_wizard_once(ha):
    ha, _ = ha
    ha.goto("http://ha.test/0bae2000_wizard4all?w=hello&lang=es")
    f = ha.frame_locator("#f")
    f.locator("text=¿Cómo te llamás?").wait_for()
    assert ha.evaluate("location.search") == ""          # consumed: back to the list does not reopen it


def test_editor_shows_the_notification_link_for_each_kind_of_panel(ha):
    ha, settings = ha
    settings["tail"] = "editor?id=hello"
    ha.goto("http://ha.test/0bae2000_wizard4all")
    link = ha.frame_locator("#f").locator("input[data-link]")
    link.wait_for()
    assert link.input_value() == "/0bae2000_wizard4all?w=hello"
    ha.goto("http://ha.test/w4a")
    link = ha.frame_locator("#f").locator("input[data-link]")
    link.wait_for()
    assert link.input_value() == "/w4a?index=%2F%3Fw%3Dhello"
