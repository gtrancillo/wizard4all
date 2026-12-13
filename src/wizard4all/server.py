import hashlib
import hmac
import json
import os
import pathlib
import re
import time
from zoneinfo import ZoneInfo
from typing import Any, Optional
import yaml
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from . import __version__
from .actions import run_actions
from .config import WizardStore, dump_yaml, format_errors, load_config
from .connections import Connections
from .engine import AnswerError, clean_answers, runner_view
from .i18n import tr
from .journal import Journal, describe, public_results
from .models import THEMES, Wizard
from .templating import make_context, render_str

STATIC = pathlib.Path(__file__).parent / "static"


def create_app(data_dir: Optional[str] = None) -> FastAPI:
    data = pathlib.Path(data_dir or os.environ.get("WIZARD4ALL_DATA", "./data")).resolve()
    data.mkdir(parents=True, exist_ok=True)
    seed = os.environ.get("WIZARD4ALL_SEED")        # folder with example data copied once into an empty data dir
    if seed and pathlib.Path(seed).is_dir() and not list((data / "wizards").glob("*.yaml")):
        import shutil
        shutil.copytree(seed, data, dirs_exist_ok=True)
    store = WizardStore(data / "wizards")
    editor_on = os.environ.get("WIZARD4ALL_EDITOR", "1") != "0"
    admin_token = os.environ.get("WIZARD4ALL_ADMIN_TOKEN", "")
    # Trusted proxy headers. WIZARD4ALL_ADMIN_GROUP: a user whose X-Remote-User-Groups contains it may use the editor
    # (the Home Assistant add-on sets "system-admin"; Supervisor's ingress sets that header and strips it from clients).
    admin_group = os.environ.get("WIZARD4ALL_ADMIN_GROUP", "").strip()
    # WIZARD4ALL_ALLOW_FROM: comma-separated client IPs allowed at all (e.g. the ingress proxy); empty = anyone.
    allow_from = {x.strip() for x in os.environ.get("WIZARD4ALL_ALLOW_FROM", "").split(",") if x.strip()}
    allow_commands = os.environ.get("WIZARD4ALL_ALLOW_COMMANDS", "0") == "1"
    journal = Journal(data / "history.jsonl")

    app = FastAPI(title="Wizard4All", version=__version__, docs_url=None, redoc_url=None, openapi_url=None)

    if allow_from:
        @app.middleware("http")
        async def only_from(request: Request, call_next):
            if (request.client.host if request.client else "") not in allow_from:
                return JSONResponse({"detail": "forbidden"}, status_code=403)
            return await call_next(request)

    @app.exception_handler(Exception)
    async def any_error(request: Request, exc: Exception):   # never answer with a plain-text 500
        return JSONResponse({"detail": describe(exc)}, status_code=500)

    def conns() -> Connections:  # config.yaml is re-read each time, like wizards
        return Connections(load_config(data / "config.yaml"))

    def tz() -> Optional[str]:
        return load_config(data / "config.yaml").timezone or os.environ.get("TZ") or None

    def default_theme() -> str:   # config.yaml theme, else WIZARD4ALL_THEME, else auto
        env = os.environ.get("WIZARD4ALL_THEME", "").strip().lower()
        return load_config(data / "config.yaml").theme or (env if env in THEMES else "auto")

    def in_admin_group(request: Request) -> bool:
        groups = request.headers.get("x-remote-user-groups", "")
        return bool(admin_group) and admin_group in {g.strip() for g in groups.split(",")}

    def admin(request: Request, x_admin_token: str = Header(default="")):
        if not editor_on:
            raise HTTPException(404, "editor disabled")
        if admin_group and in_admin_group(request):
            return
        if admin_token:
            if not hmac.compare_digest(x_admin_token.encode(), admin_token.encode()):
                raise HTTPException(401, "admin token required")
            return
        if admin_group:
            raise HTTPException(403, "only Home Assistant administrators can open the editor and the history")

    def load_or_404(wid: str) -> Wizard:
        try:
            return store.load(wid)
        except KeyError:
            raise HTTPException(404, "wizard not found")
        except ValidationError as e:
            raise HTTPException(422, {"errors": format_errors(e)})
        except yaml.YAMLError as e:
            raise HTTPException(422, {"errors": [{"path": "", "message": f"invalid YAML: {e}"}]})

    # ------------------------------------------------------------------ public
    @app.get("/healthz")
    async def health():
        return {"ok": True, "version": __version__}

    @app.get("/api/info")
    async def info(request: Request):
        # editor: whether this visitor gets the editor/history links (a non-admin behind the add-on does not)
        can_edit = editor_on and (not admin_group or bool(admin_token) or in_admin_group(request))
        return {"version": __version__, "editor": can_edit, "admin_token_required": bool(admin_token),
                "admin_group_required": bool(admin_group),
                "commands_allowed": allow_commands, "theme": default_theme(), "themes": list(THEMES),
                "language": load_config(data / "config.yaml").language or ""}

    @app.get("/api/wizards")
    async def list_wizards(lang: str = "en"):
        out = []
        for wid in store.ids():
            try:
                w = store.load(wid)
                out.append({"id": wid, "title": tr(w.title, lang), "emoji": w.emoji,
                            "description": tr(w.description, lang) or ""})
            except Exception as e:  # noqa: BLE001
                out.append({"id": wid, "title": wid, "emoji": "⚠️", "description": "invalid wizard", "invalid": True})
        return out

    def view_of(w: Wizard, wid: str, lang: str, log: bool = False) -> dict:
        c = conns()
        view = runner_view(w, wid, lang, tz(), c.state_fn(), c.fetch_default)
        view["theme"] = w.theme or default_theme()
        if log and c.reads and w.history:   # the page opened but some value could not be read: keep why
            journal.add({"kind": "load", "wizard": wid, "lang": lang, "ok": False, "reads": c.reads})
        return view

    @app.get("/api/wizards/{wid}")
    async def get_wizard(wid: str, lang: str = "en"):
        return view_of(load_or_404(wid), wid, lang, log=True)

    def ctx_for(w: Wizard, wid: str, answers: dict, c: Optional[Connections] = None, user: str = "") -> dict:
        c = c or conns()
        return make_context(answers, tz(), c.state_fn(), {"wizard": {"id": wid, "user": user}})

    def user_of(request: Request) -> str:
        """Who is answering, when a proxy says so (hass_ingress: headers: {X-Remote-User: $username};
        Home Assistant add-on ingress: X-Remote-User-Name)."""
        h = request.headers
        return (h.get("x-remote-user") or h.get("x-remote-user-name") or "")[:120]

    def answers_or_400(w: Wizard, raw: dict) -> dict:
        try:
            return clean_answers(w, raw or {})
        except AnswerError as e:
            raise HTTPException(400, {"errors": [{"path": k, "message": v} for k, v in e.errors.items()]})

    def render_summary(w: Wizard, wid: str, answers: dict, lang: str, user: str = "") -> str:
        tpl = tr(w.summary, lang)
        if not tpl:
            return ""
        try:
            return str(render_str(tpl, ctx_for(w, wid, answers, user=user)))
        except Exception as e:  # noqa: BLE001
            return f"(summary error: {e})"

    @app.post("/api/wizards/{wid}/preview")
    async def preview(wid: str, request: Request, lang: str = "en"):
        w = load_or_404(wid)
        answers = answers_or_400(w, (await request.json()).get("answers", {}))
        return {"summary": render_summary(w, wid, answers, lang, user_of(request))}

    @app.post("/api/wizards/{wid}/submit")
    async def submit(wid: str, request: Request, lang: str = "en"):
        w = load_or_404(wid)
        try:
            raw = (await request.json()).get("answers", {})
        except ValueError:
            raise HTTPException(400, "body must be JSON: {\"answers\": {...}}")
        answers = answers_or_400(w, raw)
        t0 = time.monotonic()
        user = user_of(request)
        entry: dict = {"kind": "submit", "wizard": wid, "lang": lang, "answers": answers,
                       "client": request.headers.get("user-agent", "")[:160]}
        if user:
            entry["user"] = user
        body: dict
        try:
            c = conns()
            results = await run_actions(w, answers, ctx_for(w, wid, answers, c, user), c, allow_commands)
            ok = all(r["ok"] for r in results)
            entry.update(ok=ok, results=results)
            if c.reads:
                entry["reads"] = c.reads
            body = {"ok": ok, "message": tr(w.done_message, lang) or "", "results": public_results(results)}
            if ok and not w.confirm:   # no confirm screen: show what was done on the final screen instead
                body["summary"] = entry["summary"] = render_summary(w, wid, answers, lang, user)
        except Exception as e:  # noqa: BLE001 - logged and answered as JSON, never a bare 500
            entry.update(ok=False, error=describe(e))
            body = {"ok": False, "message": "", "error": describe(e), "results": []}
        entry["ms"] = round((time.monotonic() - t0) * 1000)
        if w.history:
            body["log_id"] = journal.add(entry)["id"]
        # always 200: proxies in front (HA ingress, Cloudflare…) may replace a 5xx body with their own HTML page
        return JSONResponse(body)

    # ------------------------------------------------------------------ admin / editor
    def wizard_payload(wid: str) -> dict:
        text = store.read_text(wid)
        return {"id": wid, "yaml": text, "model": yaml.safe_load(text) or {}}

    @app.get("/api/admin/schema", dependencies=[Depends(admin)])
    async def schema():
        c = load_config(data / "config.yaml")
        return {"connections": {k: v.type for k, v in c.connections.items()},
                "commands_allowed": allow_commands,
                "field_types": ["text", "textarea", "number", "slider", "toggle", "select", "chips",
                                "multichips", "buttons", "date", "time", "info"]}

    # Server settings the editor changes (the ⚙ dialog): top-level keys of config.yaml, edited line by line so its comments
    # and ${ENV} references stay as they are; the result is validated and put back as it was if it does not load.
    SETTINGS = ("theme", "language", "timezone")

    @app.get("/api/admin/settings", dependencies=[Depends(admin)])
    async def settings_get():
        c = load_config(data / "config.yaml")
        return {"theme": default_theme(), "theme_in_config": c.theme, "theme_env": os.environ.get("WIZARD4ALL_THEME", ""),
                "language": c.language or "", "timezone": c.timezone or "", "timezone_env": os.environ.get("TZ", ""),
                "themes": list(THEMES), "version": __version__}

    @app.put("/api/admin/settings", dependencies=[Depends(admin)])
    async def settings_put(request: Request):
        body = await request.json()
        if not isinstance(body, dict):
            raise HTTPException(400, "expected a JSON object")
        bad = lambda k, m: HTTPException(422, {"errors": [{"path": k, "message": m}]})
        changes = {}
        for k in SETTINGS:
            if k not in body:
                continue
            v = str(body[k] or "").strip()
            if k == "theme" and v and v not in THEMES:
                raise bad(k, f"unknown theme '{v}'")
            if k == "language" and v and not re.fullmatch(r"[a-z]{2,3}", v):
                raise bad(k, "use a language code such as en or es")
            if k == "timezone" and v:
                try:
                    ZoneInfo(v)
                except Exception:
                    raise bad(k, f"unknown time zone '{v}' (use a name such as Europe/Madrid)")
            changes[k] = v
        path = data / "config.yaml"
        old = path.read_text(encoding="utf-8") if path.is_file() else ""
        lines = old.splitlines()
        for k, v in changes.items():
            at = [i for i, ln in enumerate(lines) if re.match(rf"{k}\s*:", ln)]
            for i in reversed(at[1:]):
                del lines[i]
            new_line = f"{k}: {json.dumps(v) if k == 'timezone' else v}" if v else None
            if at and new_line:
                lines[at[0]] = new_line
            elif at:
                del lines[at[0]]
            elif new_line:
                lines.append(new_line)
        path.write_text("\n".join(lines).strip("\n") + "\n" if any(ln.strip() for ln in lines) else "", encoding="utf-8")
        try:
            load_config(path)
        except Exception as e:
            path.write_text(old, encoding="utf-8")
            raise bad("config.yaml", str(e))
        return await settings_get()

    @app.get("/api/admin/wizards/{wid}", dependencies=[Depends(admin)])
    async def admin_get(wid: str):
        try:
            return wizard_payload(wid)
        except KeyError:
            raise HTTPException(404, "wizard not found")

    def validate_model(model: Any) -> Wizard:
        try:
            return Wizard.model_validate(model)
        except ValidationError as e:
            raise HTTPException(422, {"errors": format_errors(e)})

    def parse_yaml(text: str) -> Any:
        try:
            return yaml.safe_load(text) or {}
        except yaml.YAMLError as e:
            raise HTTPException(422, {"errors": [{"path": "", "message": f"invalid YAML: {e}"}]})

    @app.post("/api/admin/validate", dependencies=[Depends(admin)])
    async def admin_validate(request: Request):
        body = await request.json()
        model = parse_yaml(body["yaml"]) if "yaml" in body else body.get("model")
        w = validate_model(model)
        dumped = json.loads(w.model_dump_json(exclude_none=True, exclude_unset=True))
        return {"ok": True, "model": dumped, "yaml": dump_yaml(dumped)}

    @app.put("/api/admin/wizards/{wid}", dependencies=[Depends(admin)])
    async def admin_put(wid: str, request: Request):
        """Body: {model: {...}} or {yaml: "..."}. Validated before touching the file."""
        body = await request.json()
        try:
            store.path(wid)
        except KeyError:
            raise HTTPException(400, "invalid id: use lowercase letters, digits, - or _")
        if "yaml" in body:
            model, text = parse_yaml(body["yaml"]), body["yaml"]
        else:
            model = body.get("model")
            text = None
        w = validate_model(model)
        if any(a.type == "command" for a in w.on_submit) and not allow_commands:
            raise HTTPException(422, {"errors": [{"path": "on_submit", "message":
                                      "command actions are disabled on this server (WIZARD4ALL_ALLOW_COMMANDS=1)"}]})
        if text is None:
            text = dump_yaml(json.loads(w.model_dump_json(exclude_none=True, exclude_unset=True)))
        store.save_text(wid, text)
        return wizard_payload(wid)

    @app.delete("/api/admin/wizards/{wid}", dependencies=[Depends(admin)])
    async def admin_delete(wid: str):
        try:
            store.delete(wid)
        except KeyError:
            raise HTTPException(404, "wizard not found")
        return {"ok": True}

    @app.post("/api/admin/preview-model", dependencies=[Depends(admin)])
    async def preview_model(request: Request, lang: str = "en"):
        """Runner view of an unsaved model (live preview in the editor)."""
        body = await request.json()
        w = validate_model(body["model"])
        view = view_of(w, body.get("id", "preview"), lang)
        answers = None
        if "answers" in body:
            answers = answers_or_400(w, body["answers"])
            view["summary"] = render_summary(w, "preview", answers, lang)
        return view

    @app.post("/api/admin/dry-run", dependencies=[Depends(admin)])
    async def dry_run(request: Request, lang: str = "en"):
        """Renders every on_submit action with the given answers WITHOUT sending anything."""
        body = await request.json()
        w = validate_model(body["model"])
        answers = answers_or_400(w, body.get("answers", {}))
        results = await run_actions(w, answers, ctx_for(w, body.get("id", "preview"), answers), conns(),
                                    allow_commands, dry_run=True)
        return {"answers": answers, "summary": render_summary(w, "preview", answers, lang), "results": results}

    @app.get("/api/admin/history", dependencies=[Depends(admin)])
    async def history(wizard: str = "", kind: str = "", result: str = "", q: str = "", since: float = 0,
                      until: float = 0, order: str = "desc", limit: int = Query(50, ge=1, le=500),
                      offset: int = Query(0, ge=0)):
        return journal.query(wizard, kind, result, q, since, until, order, limit, offset)

    @app.get("/api/admin/history/{entry_id}", dependencies=[Depends(admin)])
    async def history_entry(entry_id: str):
        e = journal.get(entry_id)
        if not e:
            raise HTTPException(404, "entry not found")
        return e

    @app.post("/api/admin/test-connections", dependencies=[Depends(admin)])
    async def test_connections():
        t0 = time.monotonic()
        checks = await conns().test()
        ok = all(x.get("ok") for x in checks)
        e = journal.add({"kind": "test", "ok": ok, "checks": checks, "ms": round((time.monotonic() - t0) * 1000)})
        return {"ok": ok, "checks": checks, "log_id": e["id"]}

    # ------------------------------------------------------------------ static
    # Browsers must never run an old runner.js/editor.js against a newer server (an unknown field type would
    # silently render as a text box): pages link the assets with ?v=<content hash> and /static is revalidated.
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.middleware("http")
    async def no_stale_assets(request: Request, call_next):
        resp = await call_next(request)
        if request.url.path.startswith("/static/"):
            resp.headers["Cache-Control"] = "no-cache"
        return resp

    def page(name: str) -> HTMLResponse:
        html = (STATIC / name).read_text(encoding="utf-8")
        for asset in ("style.css", "runner.js", "editor.js", "history.js"):
            v = hashlib.sha1((STATIC / asset).read_bytes()).hexdigest()[:10]
            html = html.replace(f'static/{asset}"', f'static/{asset}?v={v}"')
        return HTMLResponse(html, headers={"Cache-Control": "no-cache"})

    @app.get("/")
    async def index():
        return page("index.html")

    @app.get("/history")
    async def history_page():
        if not editor_on:
            raise HTTPException(404, "editor disabled")
        return page("history.html")

    @app.get("/editor")
    async def editor_page():
        if not editor_on:
            raise HTTPException(404, "editor disabled")
        return page("editor.html")

    return app
