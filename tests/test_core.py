import json
import pytest
import yaml
from fastapi.testclient import TestClient
from wizard4all.conditions import evaluate, validate_condition
from wizard4all.engine import AnswerError, clean_answers
from wizard4all.models import Wizard
from wizard4all.templating import make_context, render
from wizard4all.server import create_app


def wiz(extra=None):
    d = {"title": "T", "steps": [
        {"id": "a", "title": "A", "fields": [
            {"id": "n", "type": "number", "min": 1, "max": 10, "required": True},
            {"id": "mood", "type": "chips", "options": [1, 2, 3], "default": 1},
        ]},
        {"id": "b", "title": "B", "show_if": {"field": "mood", "equals": 2},
         "fields": [{"id": "why", "type": "text", "required": True}]},
    ]}
    d.update(extra or {})
    return Wizard.model_validate(d)


def test_conditions():
    a = {"x": 5, "t": True, "s": "b"}
    assert evaluate({"field": "x", "gt": 3}, a) and not evaluate({"field": "x", "lt": 3}, a)
    assert evaluate({"field": "s", "in": ["a", "b"]}, a)
    assert evaluate({"all": [{"field": "t", "truthy": True}, {"not": {"field": "s", "equals": "z"}}]}, a)
    assert evaluate({"any": [{"field": "s", "equals": "z"}, {"field": "x", "equals": 5}]}, a)
    with pytest.raises(ValueError):
        validate_condition({"field": "x"})
    with pytest.raises(ValueError):
        validate_condition({"field": "x", "equals": 1, "gt": 2})


def test_clean_answers_visibility_and_types():
    w = wiz()
    assert clean_answers(w, {"n": "4", "mood": "1", "why": "ignored"}) == {"n": 4, "mood": 1}
    with pytest.raises(AnswerError) as e:
        clean_answers(w, {"n": "4", "mood": "2"})          # step b now visible -> why required
    assert "why" in e.value.errors
    with pytest.raises(AnswerError) as e:
        clean_answers(w, {"n": "99", "mood": "1"})
    assert "n" in e.value.errors
    with pytest.raises(AnswerError):
        clean_answers(w, {"n": 3, "mood": "77"})           # not an option


def test_template_native_types_and_strings():
    ctx = make_context({"days": 7, "on": True})
    out = render({"d": "{{ days }}", "b": "{{ on }}", "s": "x {{ days }}", "l": ["{{ days + 1 }}"]}, ctx)
    assert out == {"d": 7, "b": True, "s": "x 7", "l": [8]}
    assert render("{{ (now() + timedelta(days=days)).year > 2000 }}", ctx) is True


def test_sandbox_blocks_attribute_escape():
    with pytest.raises(Exception):
        render("{{ ''.__class__.__mro__[1].__subclasses__() }}", make_context({}))


def test_model_rejects_bad_things():
    with pytest.raises(Exception):
        Wizard.model_validate({"title": "x", "steps": [{"id": "a", "title": "a", "fields": [{"id": "1bad"}]}]})
    with pytest.raises(Exception):
        Wizard.model_validate({"title": "x", "steps": [{"id": "a", "title": "a", "fields": [{"id": "f", "type": "select"}]}]})
    with pytest.raises(Exception):
        Wizard.model_validate({"title": "x", "steps": [{"id": "a", "title": "a"}], "on_submit": [{"type": "homeassistant", "connection": "ha"}]})


@pytest.fixture
def client(tmp_path, monkeypatch):
    (tmp_path / "wizards").mkdir()
    (tmp_path / "config.yaml").write_text(yaml.safe_dump({"connections": {
        "ha": {"type": "homeassistant", "url": "http://ha.test:8123", "token": "TKN"},
        "api": {"type": "http", "base_url": "http://api.test"}}}))
    (tmp_path / "wizards" / "demo.yaml").write_text(yaml.safe_dump({
        "title": {"en": "Demo", "es": "Demostración"}, "summary": "{{ n }} dias",
        "steps": [{"id": "a", "title": {"en": "A", "es": "Uno"}, "fields": [
            {"id": "n", "type": "slider", "min": 1, "max": 9, "default": 3},
            {"id": "ok", "type": "toggle", "default": True}]}],
        "done_message": "ok!",
        "on_submit": [
            {"type": "homeassistant", "connection": "ha", "script": "do_it", "data": {"dias": "{{ n }}"}},
            {"type": "webhook", "connection": "api", "url": "/x", "body": {"v": "{{ n }}"}},
            {"type": "webhook", "url": "http://never.test/", "when": {"field": "ok", "equals": False}},
        ]}))
    sent = []
    import httpx
    real = httpx.AsyncClient

    def handler(request):
        if request.method == "GET" and "/api/states/" in request.url.path:   # does the script exist?
            return httpx.Response(404 if request.url.path.endswith(".missing") else 200, json={"state": "off"})
        sent.append((request.method, str(request.url), request.headers.get("authorization"),
                     json.loads(request.content) if request.content else None))
        return httpx.Response(200, json=[])

    class Mocked(real):
        def __init__(self, *a, **k):
            k["transport"] = httpx.MockTransport(handler)
            super().__init__(*a, **k)
    monkeypatch.setattr("wizard4all.actions.webhook.httpx.AsyncClient", Mocked)
    monkeypatch.setattr("wizard4all.actions.homeassistant.httpx.AsyncClient", Mocked)
    c = TestClient(create_app(str(tmp_path)))
    c.sent = sent
    return c


def test_api_view_languages_and_defaults(client):
    assert client.get("/api/wizards?lang=es").json()[0]["title"] == "Demostración"
    v = client.get("/api/wizards/demo?lang=es").json()
    assert v["title"] == "Demostración" and v["steps"][0]["title"] == "Uno"
    assert v["steps"][0]["fields"][0]["default"] == 3


def test_submit_runs_actions_in_order_with_native_types(client):
    r = client.post("/api/wizards/demo/submit", json={"answers": {"n": "5", "ok": True}})
    assert r.status_code == 200 and r.json()["ok"] and r.json()["message"] == "ok!"
    (m1, u1, auth, b1), (m2, u2, _, b2) = client.sent
    assert u1 == "http://ha.test:8123/api/services/script/turn_on" and auth == "Bearer TKN"
    assert b1 == {"entity_id": "script.do_it", "variables": {"dias": 5}}
    assert u2 == "http://api.test/x" and b2 == {"v": 5}
    res = r.json()["results"]
    assert res[2]["skipped"] is True and len(client.sent) == 2


def test_submit_validation_error(client):
    r = client.post("/api/wizards/demo/submit", json={"answers": {"n": 100}})
    assert r.status_code == 400 and r.json()["detail"]["errors"][0]["path"] == "n"
    assert client.sent == []


def test_preview_summary(client):
    assert client.post("/api/wizards/demo/preview", json={"answers": {"n": 4}}).json()["summary"] == "4 dias"


def test_unknown_and_traversal(client):
    assert client.get("/api/wizards/nope").status_code == 404
    assert client.get("/api/wizards/..%2Fconfig").status_code in (404, 422)


def test_admin_save_validate_dryrun(client):
    model = {"title": "N", "steps": [{"id": "s", "title": "S", "fields": [{"id": "q", "type": "text"}]}],
             "on_submit": [{"type": "webhook", "url": "http://x.test", "body": {"q": "{{ q }}"}}]}
    r = client.put("/api/admin/wizards/new-one", json={"model": model})
    assert r.status_code == 200 and "new-one" in [w["id"] for w in client.get("/api/wizards").json()]
    assert yaml.safe_load(r.json()["yaml"])["title"] == "N"
    bad = client.put("/api/admin/wizards/bad", json={"model": {"title": "x", "steps": []}})
    assert bad.status_code == 422 and bad.json()["detail"]["errors"]
    d = client.post("/api/admin/dry-run", json={"model": model, "answers": {"q": "hi"}}).json()
    assert d["results"][0]["plan"]["body"] == {"q": "hi"} and client.sent == []
    assert client.put("/api/admin/wizards/Bad Id", json={"model": model}).status_code in (400, 404, 422)


def test_commands_disabled_by_default(client):
    model = {"title": "C", "steps": [{"id": "s", "title": "S"}], "on_submit": [{"type": "command", "argv": ["echo", "x"]}]}
    r = client.put("/api/admin/wizards/cmd", json={"model": model})
    assert r.status_code == 422 and "disabled" in json.dumps(r.json())


def test_command_action_when_allowed(tmp_path, monkeypatch):
    monkeypatch.setenv("WIZARD4ALL_ALLOW_COMMANDS", "1")
    (tmp_path / "wizards").mkdir()
    (tmp_path / "wizards" / "c.yaml").write_text(yaml.safe_dump({"title": "C", "steps": [{"id": "s", "title": "S", "fields": [{"id": "w", "type": "text"}]}],
        "on_submit": [{"type": "command", "argv": ["sh", "-c", "echo got:$W; cat"], "env": {"W": "{{ w }}"}}]}))
    c = TestClient(create_app(str(tmp_path)))
    r = c.post("/api/wizards/c/submit", json={"answers": {"w": "a b; rm -rf /"}}).json()
    assert r["ok"] and "got:a b; rm -rf /" in r["results"][0]["detail"]


def test_admin_token(tmp_path, monkeypatch):
    monkeypatch.setenv("WIZARD4ALL_ADMIN_TOKEN", "s3")
    c = TestClient(create_app(str(tmp_path)))
    assert c.get("/api/admin/schema").status_code == 401
    assert c.get("/api/admin/schema", headers={"X-Admin-Token": "s3"}).status_code == 200


def test_examples_validate_and_submit(tmp_path):
    import glob, shutil
    files = glob.glob("examples/data/wizards/*.yaml")
    assert len(files) >= 3
    for f in files:
        Wizard.model_validate(yaml.safe_load(open(f, encoding="utf-8")))
    shutil.copytree("examples/data", tmp_path / "d")
    c = TestClient(create_app(str(tmp_path / "d")))
    assert {w["id"] for w in c.get("/api/wizards").json()} >= {"hello", "pizza", "survey"}
    # conditional steps: pizza without delivery needs no address, with delivery it does
    ok = c.post("/api/wizards/pizza/submit", json={"answers": {"size": "large", "toppings": ["ham"], "delivery": False}})
    assert ok.status_code == 200 and ok.json()["ok"]
    bad = c.post("/api/wizards/pizza/submit", json={"answers": {"size": "large", "delivery": True}})
    assert bad.status_code == 400 and bad.json()["detail"]["errors"][0]["path"] == "address"
    s = c.post("/api/wizards/pizza/preview?lang=es", json={"answers": {"size": "small", "toppings": ["ham", "olives"], "delivery": True, "address": "Calle 1 y 2"}})
    assert s.json()["summary"].startswith("Pizza small con ham, olives")
    assert c.post("/api/wizards/survey/submit", json={"answers": {"rating": 2}}).status_code == 400
    assert c.post("/api/wizards/survey/submit", json={"answers": {"rating": 5}}).json()["ok"]
    assert (tmp_path / "d" / "history.jsonl").read_text().count("\n") == 2


def test_static_js_is_syntactically_valid():
    import pathlib, re, shutil, subprocess
    static = pathlib.Path("src/wizard4all/static")
    assert "g.Wizard4All = " in (static / "runner.js").read_text(encoding="utf-8")
    if shutil.which("node"):
        for f in ("runner.js", "editor.js", "history.js"):
            subprocess.run(["node", "--check", str(static / f)], check=True)
        html = (static / "index.html").read_text(encoding="utf-8")
        script = re.findall(r"<script>(.*?)</script>", html, re.S)[-1]
        tmp = pathlib.Path("/tmp/_idx_check.js"); tmp.write_text(script, encoding="utf-8")
        subprocess.run(["node", "--check", str(tmp)], check=True)


def test_seed_examples_into_empty_data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("WIZARD4ALL_SEED", "examples/data")
    c = TestClient(create_app(str(tmp_path / "fresh")))
    assert {"hello", "pizza", "survey"} <= {w["id"] for w in c.get("/api/wizards").json()}
    (tmp_path / "fresh" / "wizards" / "hello.yaml").unlink()
    c2 = TestClient(create_app(str(tmp_path / "fresh")))      # not empty -> no reseeding
    assert "hello" not in {w["id"] for w in c2.get("/api/wizards").json()}


def test_show_title_flag_reaches_the_view():
    from wizard4all.models import Wizard
    from wizard4all.engine import runner_view
    base = {"title": "T", "steps": [{"id": "s", "title": "S", "fields": [{"id": "a", "type": "text", "label": "A"}]}]}
    v = lambda m: runner_view(Wizard.model_validate(m), "x", "en", None, lambda *a: None, lambda *a: None)
    assert v(base)["show_title"] is True
    assert v({**base, "show_title": False})["show_title"] is False


def test_step_title_is_optional():
    from wizard4all.models import Wizard
    from wizard4all.engine import runner_view
    m = Wizard.model_validate({"title": "T", "steps": [{"id": "s", "fields": [{"id": "a", "type": "text", "label": "A"}]}]})
    assert runner_view(m, "x", "en", None, lambda *a: None, lambda *a: None)["steps"][0]["title"] in ("", None)


def test_buttons_field_and_optional_confirm(tmp_path):
    d = {"title": "T", "confirm": False, "summary": "snooze {{ snooze }}", "history": False, "steps": [
        {"id": "a", "fields": [{"id": "snooze", "type": "buttons", "options": [0, 15, "other"]}]},
        {"id": "b", "show_if": {"field": "snooze", "equals": "other"},
         "fields": [{"id": "minutes", "type": "number", "min": 1, "required": True}]}]}
    w = Wizard.model_validate(d)
    assert clean_answers(w, {"snooze": "15", "minutes": 9}) == {"snooze": 15}      # options keep their type
    assert clean_answers(w, {"snooze": "other", "minutes": "9"}) == {"snooze": "other", "minutes": 9}
    with pytest.raises(AnswerError):
        clean_answers(w, {"snooze": "7"})
    with pytest.raises(ValueError):
        Wizard.model_validate({"title": "T", "steps": [{"id": "a", "fields": [{"id": "x", "type": "buttons"}]}]})
    (tmp_path / "wizards").mkdir()
    (tmp_path / "wizards" / "snooze.yaml").write_text(yaml.safe_dump(d))
    c = TestClient(create_app(str(tmp_path)))
    assert c.get("/api/wizards/snooze").json()["confirm"] is False
    r = c.post("/api/wizards/snooze/submit", json={"answers": {"snooze": 15}}).json()
    assert r["ok"] and r["summary"] == "snooze 15"          # summary moves to the final screen
    d["confirm"] = True
    (tmp_path / "wizards" / "snooze.yaml").write_text(yaml.safe_dump(d))
    assert "summary" not in c.post("/api/wizards/snooze/submit", json={"answers": {"snooze": 15}}).json()


def test_pages_link_versioned_assets_and_buttons_have_no_fallback_label(tmp_path):
    (tmp_path / "wizards").mkdir()
    (tmp_path / "wizards" / "b.yaml").write_text(yaml.safe_dump({"title": "T", "steps": [{"id": "a", "fields": [
        {"id": "ok", "type": "buttons", "options": ["yes"]}, {"id": "n", "type": "text"}]}]}))
    c = TestClient(create_app(str(tmp_path)))
    for url in ("/", "/editor"):
        r = c.get(url)
        assert "static/runner.js?v=" in r.text and r.headers["cache-control"] == "no-cache"
    assert c.get("/static/runner.js").headers["cache-control"] == "no-cache"
    f = {x["id"]: x for x in c.get("/api/wizards/b").json()["steps"][0]["fields"]}
    assert f["ok"]["label"] == "" and f["n"]["label"] == "n"


def test_history_logs_exchanges_and_never_answers_5xx(tmp_path, monkeypatch):
    """A failing destination is answered as JSON 200 (proxies may swap 5xx bodies for HTML) and the history keeps
    what was sent and why it failed, with the token masked; the history API filters and returns one entry."""
    monkeypatch.setenv("T_TOK", "supersecret")
    d = tmp_path / "d"
    (d / "wizards").mkdir(parents=True)
    (d / "config.yaml").write_text(yaml.safe_dump({"connections": {
        "ha": {"type": "homeassistant", "url": "http://127.0.0.1:9", "token": "${T_TOK}"}}}))
    (d / "wizards" / "bat.yaml").write_text(yaml.safe_dump({"title": "B", "confirm": False,
        "steps": [{"id": "a", "fields": [
            {"id": "pct", "type": "info", "text": "{{ state('ha', 'sensor.x') }}"},
            {"id": "r", "type": "buttons", "default": "ok", "options": ["ok"]}]}],
        "on_submit": [{"type": "homeassistant", "connection": "ha", "script": "w4a_bat"}]}))
    (d / "wizards" / "hi.yaml").write_text(yaml.safe_dump({"title": "H", "steps": [{"id": "a", "fields": [{"id": "x", "type": "text"}]}]}))
    c = TestClient(create_app(str(d)))
    assert c.get("/api/wizards/bat").status_code == 200                      # read fails → a "load" entry
    r = c.post("/api/wizards/bat/submit", json={"answers": {"r": "ok"}})
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/json")
    body = r.json()
    assert body["ok"] is False and "cannot reach Home Assistant" in body["results"][0]["error"] and "trace" not in body["results"][0]
    assert c.post("/api/wizards/hi/submit", json={"answers": {"x": "y"}}).json()["ok"]
    bad = c.post("/api/wizards/hi/submit", content=b"not json", headers={"Content-Type": "application/json"})
    assert bad.status_code == 400 and "detail" in bad.json()

    raw = (d / "history.jsonl").read_text()
    assert "supersecret" not in raw and "Bearer ***" in raw
    h = c.get("/api/admin/history").json()
    assert h["total"] == 3 and h["wizards"] == ["bat", "hi"] and h["items"][0]["wizard"] == "hi"
    assert c.get("/api/admin/history?order=asc").json()["items"][0]["kind"] == "load"
    errs = c.get("/api/admin/history?result=error&wizard=bat&kind=submit").json()
    assert errs["total"] == 1 and "cannot reach" in errs["items"][0]["info"]
    assert c.get("/api/admin/history?q=w4a_bat").json()["total"] == 1
    assert c.get("/api/admin/history?since=9999999999").json()["total"] == 0
    e = c.get("/api/admin/history/" + body["log_id"]).json()
    req = e["results"][0]["trace"]["request"]
    assert req["url"].endswith("/api/services/script/turn_on") and req["body"]["entity_id"] == "script.w4a_bat"
    assert req["body"]["variables"] == {"r": "ok"}
    assert c.get("/api/admin/history/nope").status_code == 404
    t = c.post("/api/admin/test-connections").json()
    assert t["ok"] is False and t["checks"][0]["connection"] == "ha" and t["checks"][0]["error"]
    assert "history.js?v=" in c.get("/history").text


def test_conditions_python_and_js_agree(tmp_path):
    """conditions.py and runner.js cond() must give the same answer for the same input (CLAUDE.md invariant)."""
    import pathlib, shutil, subprocess
    if not shutil.which("node"):
        pytest.skip("node not installed")
    values = [None, "", "a", "true", "True", "false", True, False, 0, 1, 2, 2.0, 2.5, "2", "2.0", [], [1], "x y"]
    conds = []
    for v in values:
        for op in ("equals", "not_equals", "gt", "lt", "truthy"):
            conds.append({"field": "f", op: v})
        conds.append({"field": "f", "in": [v, "zz"]})
        conds.append({"field": "f", "not_in": [v]})
    cases = [{"c": c, "a": {"f": v}} for c in conds for v in values] + [{"c": {"field": "missing", "equals": None}, "a": {}}]
    py = [evaluate(x["c"], x["a"]) for x in cases]
    runner = pathlib.Path("src/wizard4all/static/runner.js").read_text(encoding="utf-8")
    js = (tmp_path / "c.js")
    js.write_text("const g = {}; (function(){" + runner.split("(function (g) {", 1)[1].rsplit("})(", 1)[0] +
                  "})(); const cases = " + json.dumps(cases) + "; console.log(JSON.stringify(cases.map(x => g.Wizard4All.cond(x.c, x.a))));",
                  encoding="utf-8")
    out = json.loads(subprocess.run(["node", str(js)], capture_output=True, text=True, check=True).stdout)
    diff = [(cases[i], py[i], out[i]) for i in range(len(cases)) if py[i] != out[i]]
    assert not diff, diff[:5]


def test_reserved_field_ids_and_lang_is_sanitized(tmp_path):
    with pytest.raises(Exception, match="reserved"):
        Wizard.model_validate({"title": "T", "steps": [{"id": "a", "fields": [{"id": "state", "type": "text"}]}]})
    html = TestClient(create_app(str(tmp_path))).get("/").text
    assert "pickLang" in html and "qs.get('lang') ||" not in html


def test_admin_group_user_header_and_allowed_clients(tmp_path, monkeypatch):
    # behind the Home Assistant add-on: Supervisor's ingress sends the user's groups; admins carry "system-admin"
    monkeypatch.setenv("WIZARD4ALL_ADMIN_GROUP", "system-admin")
    c = TestClient(create_app(str(tmp_path)))
    admin = {"X-Remote-User-Groups": "system-admin,system-users", "X-Remote-User-Name": "ana"}
    user = {"X-Remote-User-Groups": "system-users", "X-Remote-User-Name": "bob"}
    assert c.get("/api/admin/schema", headers=admin).status_code == 200
    r = c.get("/api/admin/schema", headers=user)
    assert r.status_code == 403 and "administrators" in r.json()["detail"]
    assert c.get("/api/admin/schema").status_code == 403
    assert c.get("/api/info", headers=admin).json()["editor"] is True
    assert c.get("/api/info", headers=user).json()["editor"] is False
    # the user name of Supervisor's ingress is logged and reaches templates like hass_ingress' X-Remote-User
    (tmp_path / "wizards" / "u.yaml").write_text(
        "title: U\nconfirm: false\nsummary: '{{ wizard.user }}'\nsteps: [{id: a, fields: [{id: x, type: text}]}]\n", encoding="utf-8")
    log_id = c.post("/api/wizards/u/submit", json={"answers": {}}, headers=user).json()["log_id"]
    entry = c.get(f"/api/admin/history/{log_id}", headers=admin).json()
    assert entry["user"] == "bob" and entry["summary"] == "bob"
    # WIZARD4ALL_ALLOW_FROM: only the ingress proxy may connect (TestClient's client is "testclient")
    monkeypatch.setenv("WIZARD4ALL_ALLOW_FROM", "172.30.32.2")
    assert TestClient(create_app(str(tmp_path))).get("/api/wizards").status_code == 403
    monkeypatch.setenv("WIZARD4ALL_ALLOW_FROM", "172.30.32.2,testclient")
    assert TestClient(create_app(str(tmp_path))).get("/api/wizards").status_code == 200


def test_addon_files_are_consistent():
    import pathlib, re
    root = pathlib.Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load((root / "addon" / "config.yaml").read_text(encoding="utf-8"))
    version = re.search(r'^version = "(.+)"', (root / "pyproject.toml").read_text(), re.M).group(1)
    assert cfg["version"] == version, "addon/config.yaml version must match pyproject.toml"
    assert f"ghcr.io/gtrancillo/wizard4all:{version}" in (root / "addon" / "Dockerfile").read_text()
    assert cfg["ingress"] and cfg["ingress_port"] == 8099 and cfg["homeassistant_api"] and "ports" not in cfg
    assert set(cfg["options"]) == set(cfg["schema"])
    for lang in ("en", "es"):
        tr = yaml.safe_load((root / "addon" / "translations" / f"{lang}.yaml").read_text(encoding="utf-8"))
        assert set(tr["configuration"]) == set(cfg["options"])
    seed = yaml.safe_load((root / "addon" / "seed-config.yaml").read_text(encoding="utf-8"))
    assert seed["connections"]["ha"] == {"type": "homeassistant", "url": "http://supervisor/core",
                                         "token": "${SUPERVISOR_TOKEN}"}
    assert yaml.safe_load((root / "repository.yaml").read_text())["url"] == cfg["url"]


def test_finish_options_validate_and_reach_the_view():
    from wizard4all.engine import runner_view
    base = {"title": "T", "steps": [{"id": "s", "fields": [{"id": "a", "type": "text", "label": "A"}]}]}
    v = lambda m: runner_view(Wizard.model_validate(m), "x", "en", None, lambda *a: None, lambda *a: None)
    assert (v(base)["finish"], v(base)["finish_delay"]) == ("stay", 3)
    got = v({**base, "finish": "url", "finish_url": "/lovelace/0", "finish_delay": 0})
    assert (got["finish"], got["finish_url"], got["finish_delay"]) == ("url", "/lovelace/0", 0)
    assert v({**base, "finish": "close"})["finish"] == "close"
    for bad in ({"finish": "url"}, {"finish": "url", "finish_url": " "}, {"finish": "away"}, {"finish_delay": -1}):
        with pytest.raises(Exception):
            Wizard.model_validate({**base, **bad})


def test_theme_comes_from_the_wizard_then_config_then_env(tmp_path, monkeypatch):
    wz = tmp_path / "wizards"
    wz.mkdir()
    step = {"steps": [{"id": "s", "fields": [{"id": "a", "type": "text"}]}]}
    (wz / "plain.yaml").write_text(yaml.safe_dump({"title": "P", **step}))
    (wz / "own.yaml").write_text(yaml.safe_dump({"title": "O", "theme": "retro", **step}))
    c = TestClient(create_app(str(tmp_path)))
    theme = lambda wid: c.get(f"/api/wizards/{wid}").json()["theme"]
    assert (theme("plain"), theme("own"), c.get("/api/info").json()["theme"]) == ("auto", "retro", "auto")
    monkeypatch.setenv("WIZARD4ALL_THEME", "classic")
    assert (theme("plain"), theme("own")) == ("classic", "retro")
    monkeypatch.setenv("WIZARD4ALL_THEME", "nonsense")          # an unknown value falls back to auto
    assert theme("plain") == "auto"
    (tmp_path / "config.yaml").write_text("theme: dark\n")       # config.yaml wins over the variable
    monkeypatch.setenv("WIZARD4ALL_THEME", "classic")
    assert (theme("plain"), theme("own"), c.get("/api/info").json()["theme"]) == ("dark", "retro", "dark")
    with pytest.raises(Exception):
        Wizard.model_validate({"title": "B", "theme": "neon", **step})
    assert c.get("/static/fonts/PressStart2P-Regular.ttf").status_code == 200


def test_a_script_that_does_not_exist_is_an_error_not_a_silent_ok(client, tmp_path):
    (tmp_path / "wizards" / "gone.yaml").write_text(yaml.safe_dump({
        "title": "G", "steps": [{"id": "a", "fields": [{"id": "x", "type": "text"}]}],
        "on_submit": [{"type": "homeassistant", "connection": "ha", "script": "missing"}]}))
    r = client.post("/api/wizards/gone/submit", json={"answers": {"x": "y"}}).json()
    assert r["ok"] is False and "script.missing does not exist" in r["results"][0]["error"]
    assert client.sent == []                                   # turn_on is never called


def test_editor_changes_the_server_theme_keeping_config_comments(tmp_path):
    cfg = tmp_path / "config.yaml"
    cfg.write_text("# my comment\ntimezone: Europe/Madrid\ntheme: dark\nconnections: {}\n")
    c = TestClient(create_app(str(tmp_path)))
    assert c.get("/api/admin/settings").json()["theme"] == "dark"
    assert c.put("/api/admin/settings", json={"theme": "retro"}).json()["theme"] == "retro"
    text = cfg.read_text()
    assert "# my comment" in text and "timezone: Europe/Madrid" in text and text.count("theme:") == 1
    assert c.get("/api/info").json()["theme"] == "retro"
    assert c.put("/api/admin/settings", json={"theme": "neon"}).status_code == 422
    assert c.put("/api/admin/settings", json={"theme": ""}).json()["theme"] == "auto" and "theme:" not in cfg.read_text()


def test_settings_language_and_timezone(tmp_path):
    cfg = tmp_path / "config.yaml"
    cfg.write_text("# keep me\ntimezone: Europe/Madrid  # old\n")
    c = TestClient(create_app(str(tmp_path)))
    s = c.put("/api/admin/settings", json={"language": "es", "timezone": "America/Guayaquil"}).json()
    assert (s["language"], s["timezone"]) == ("es", "America/Guayaquil")
    assert c.get("/api/info").json()["language"] == "es"
    assert "# keep me" in cfg.read_text() and cfg.read_text().count("timezone:") == 1
    assert c.put("/api/admin/settings", json={"timezone": "Mars/Olympus"}).status_code == 422
    assert c.put("/api/admin/settings", json={"language": "Spanish"}).status_code == 422
    assert c.put("/api/admin/settings", json={"language": ""}).json()["language"] == ""
    assert "language:" not in cfg.read_text() and "America/Guayaquil" in cfg.read_text()
