"""Browser tests for the no-code editor (skipped when Playwright/Chromium are not available)."""
import json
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


def test_finish_goes_to_a_home_assistant_page_without_reloading(ha, base):
    """finish: url inside a HA panel moves HA itself (its router: pushState + location-changed), not the iframe."""
    pg, settings = ha
    wiz = ("title: Fin\nconfirm: false\nfinish: url\nfinish_url: /lovelace/cocina\nfinish_delay: 1\n"
           "steps:\n  - id: s\n    fields:\n      - {id: ok, type: buttons, options: [{value: si, label: Sí}]}\non_submit: []\n")
    req = urllib.request.Request(base + "/api/admin/wizards/fin", data=json.dumps({"yaml": wiz}).encode(), method="PUT",
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req)
    pg.route("http://ha.test/w4a", lambda r: r.fulfill(content_type="text/html", body=(
        '<html><body style="margin:0"><home-assistant></home-assistant><script>window.moves=[];'
        'addEventListener("location-changed",()=>moves.push(location.pathname))</script>'
        '<iframe id="f" src="/api/ingress/tok/?w=fin&lang=es" style="width:100%;height:780px;border:0"></iframe></body></html>')))
    pg.goto("http://ha.test/w4a")
    f = pg.frame_locator("#f")
    f.locator("text=Sí").click()
    f.locator("text=Enviar").click()
    f.locator("text=Continuando en 1 s…").wait_for()
    pg.wait_for_function("window.moves.length > 0", timeout=4000)
    assert pg.evaluate("window.moves") == ["/lovelace/cocina"]       # same document: HA's router, no reload


def test_finish_can_be_cancelled(ha, base):
    pg, _ = ha
    wiz = ("title: Fin2\nconfirm: false\nfinish: url\nfinish_url: https://example.invalid/\nfinish_delay: 2\n"
           "steps:\n  - id: s\n    fields:\n      - {id: ok, type: buttons, options: [{value: si, label: Sí}]}\non_submit: []\n")
    req = urllib.request.Request(base + "/api/admin/wizards/fin2", data=json.dumps({"yaml": wiz}).encode(), method="PUT",
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req)
    pg.goto(base + "/?w=fin2&lang=es")
    pg.locator("text=Sí").click(); pg.locator("text=Enviar").click()
    pg.locator("text=Quedarme acá").click()
    pg.wait_for_timeout(2500)
    assert pg.url.startswith(base) and pg.locator("text=Ya podés cerrar esta pantalla.").count() == 1


def test_yaml_tab_follows_the_open_wizard_applies_live_and_saves_as_typed(page, base):
    page.click('.tabs button[data-tab="y"]')
    assert "pizza" in page.input_value("#ytext").lower()
    page.select_option("#sel", "hello"); page.wait_for_timeout(600)
    text = page.input_value("#ytext")
    assert "name" in text and "pizza" not in text.lower()          # the YAML tab shows the newly opened wizard
    edited = "# my comment\n" + text.replace("Hello", "Howdy", 1)
    page.fill("#ytext", edited); page.wait_for_timeout(1200)
    assert page.input_value('#tab-b input[data-p="title.en"]') == "Howdy"   # applied to the builder by itself
    page.click("#save"); page.wait_for_timeout(800)
    saved = json.load(urllib.request.urlopen(base + "/api/admin/wizards/hello"))["yaml"]
    assert saved.startswith("# my comment") and "Howdy" in saved      # saved as typed, comments kept


def test_theme_from_the_link_wins_and_is_kept_on_the_way_back(page, base):
    wiz = "title: Th\ntheme: classic\nsteps:\n  - id: s\n    fields:\n      - {id: a, type: text}\non_submit: []\n"
    req = urllib.request.Request(base + "/api/admin/wizards/th", data=json.dumps({"yaml": wiz}).encode(), method="PUT",
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req)
    theme = lambda: page.evaluate("document.documentElement.dataset.theme")
    page.goto(base + "/?w=th&lang=es"); page.locator(".card").wait_for()
    assert theme() == "classic"                                  # the wizard's own theme
    assert page.evaluate("getComputedStyle(document.querySelector('.bar')).height") == "20px"
    page.goto(base + "/?w=th&lang=es&theme=retro"); page.locator(".card").wait_for()
    assert theme() == "retro"                                    # the link wins
    assert "Press Start 2P" in page.evaluate("getComputedStyle(document.body).fontFamily")
    page.goto(base + "/?lang=es&theme=retro"); page.locator(".item").first.wait_for()
    assert theme() == "retro" and "theme=retro" in page.locator(".item").first.get_attribute("href")
    page.goto(base + "/?w=th&theme=<x>"); page.locator(".card").wait_for()
    assert theme() == "classic"                                  # anything unknown is ignored


def test_editor_preview_theme_picker(page, base):
    page.goto(base + "/editor"); page.locator("#pv .card").wait_for()
    page.select_option("#ptheme", "dark")
    page.wait_for_function("document.querySelector('#pv').dataset.theme === 'dark'")
    page.select_option("#ptheme", "")
    page.wait_for_function("['auto','light','dark','classic','retro'].includes(document.querySelector('#pv').dataset.theme) && document.querySelector('#pv').dataset.theme !== 'dark'")


def test_options_can_be_sorted_and_dragged(page, base):
    wiz = ("title: Ord\nsteps:\n  - id: s\n    fields:\n      - id: m\n        type: buttons\n        options:\n"
           "          - {value: 30, label: '30'}\n          - {value: 5, label: '5'}\n          - {value: 120, label: '120'}\n"
           "      - id: c\n        type: chips\n        options: [{value: rojo}, {value: azul}, {value: verde}]\non_submit: []\n")
    req = urllib.request.Request(base + "/api/admin/wizards/ord", data=json.dumps({"yaml": wiz}).encode(), method="PUT",
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req)
    page.goto(base + "/editor"); page.locator("#pv .card").wait_for()
    page.select_option("#sel", "ord"); page.locator('[data-drag="steps.0.fields.0.options"]').first.wait_for()
    opts = lambda n: page.eval_on_selector_all(f'[data-drag="steps.0.fields.{n}.options"] input[data-p$=".value"]',
                                               "xs => xs.map(x => x.value)")
    page.click('[data-act=opt-sort][data-d="1"][data-p="steps.0.fields.0.options"]')
    assert opts(0) == ["5", "30", "120"]                         # numbers as numbers, not as text
    page.click('[data-act=opt-sort][data-d="-1"][data-p="steps.0.fields.0.options"]')
    assert opts(0) == ["120", "30", "5"]
    page.click('[data-act=opt-sort][data-d="1"][data-p="steps.0.fields.1.options"]')
    assert opts(1) == ["azul", "rojo", "verde"]
    rows = page.locator('[data-drag="steps.0.fields.0.options"]')
    rows.nth(2).locator("[data-handle]").drag_to(rows.nth(0))
    assert opts(0) == ["5", "120", "30"]
