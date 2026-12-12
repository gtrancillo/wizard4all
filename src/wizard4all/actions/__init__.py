"""Submit destinations. Each action: render(templates) -> plan dict ; execute(plan, trace) -> detail str.

`trace` is filled by the executor with what was really sent (`request`) and what came back (`response`), so every
call can be inspected later in the history page. Secrets in headers are masked before anything is stored."""
import asyncio
import json
import re
import time
from typing import Any
from ..conditions import evaluate
from ..models import Wizard, WebhookAction, HomeAssistantAction, MqttAction, CommandAction, HAConnection, HttpConnection, MqttConnection
from ..templating import render
from ..connections import Connections, ConnectionError_
from . import webhook, homeassistant, mqtt, command

PLANNERS = {
    "webhook": webhook.plan, "homeassistant": homeassistant.plan,
    "mqtt": mqtt.plan, "command": command.plan,
}
EXECUTORS = {
    "webhook": webhook.execute, "homeassistant": homeassistant.execute,
    "mqtt": mqtt.execute, "command": command.execute,
}


_SECRET = re.compile(r"auth|token|key|secret|pass|cookie|signature", re.I)
BODY_MAX = 4000


def mask_headers(h: dict) -> dict:
    out = {}
    for k, v in (h or {}).items():
        if _SECRET.search(str(k)):
            v = str(v)
            out[k] = (v.split(" ", 1)[0] + " ***") if " " in v else "***"
        else:
            out[k] = v
    return out


def clip(text: Any, n: int = BODY_MAX) -> Any:
    if isinstance(text, bytes):
        text = text.decode(errors="replace")
    if isinstance(text, str) and len(text) > n:
        return text[:n] + f"… [+{len(text) - n} chars]"
    return text


def http_response(r) -> dict:
    """What an httpx response looked like, for the history (body parsed when it is JSON)."""
    try:
        body = r.json()
    except Exception:  # noqa: BLE001
        body = clip(r.text)
    return {"status": r.status_code, "reason": r.reason_phrase,
            "headers": {k: v for k, v in r.headers.items() if k.lower() in ("content-type", "server", "date", "location")},
            "body": body}


async def run_actions(w: Wizard, answers: dict, ctx: dict, conns: Connections,
                      allow_commands: bool, dry_run: bool = False) -> list[dict]:
    results = []
    for i, a in enumerate(w.on_submit):
        name = a.name or f"{a.type}#{i + 1}"
        if not evaluate(a.when, answers):
            results.append({"name": name, "type": a.type, "ok": True, "skipped": True})
            continue
        trace: dict = {}
        try:
            if a.type == "command" and not allow_commands:
                raise PermissionError("command actions are disabled (set WIZARD4ALL_ALLOW_COMMANDS=1)")
            plan = PLANNERS[a.type](a, ctx, answers, conns)
            if dry_run:
                results.append({"name": name, "type": a.type, "ok": True, "dry_run": True, "plan": plan})
                continue
            t0 = time.monotonic()
            try:
                detail = await EXECUTORS[a.type](a, plan, conns, trace)
            finally:
                trace["ms"] = round((time.monotonic() - t0) * 1000)
            results.append({"name": name, "type": a.type, "ok": True, "detail": detail, "trace": trace})
        except Exception as e:  # noqa: BLE001 - report every failure to the caller
            msg = str(e) or type(e).__name__
            results.append({"name": name, "type": a.type, "ok": False, "error": msg,
                            "trace": trace})
            if not a.continue_on_error:
                break
    return results
