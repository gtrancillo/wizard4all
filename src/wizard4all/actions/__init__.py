"""Submit destinations. Each action: render(templates) -> plan dict ; execute(plan) -> detail str."""
import asyncio
import json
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


async def run_actions(w: Wizard, answers: dict, ctx: dict, conns: Connections,
                      allow_commands: bool, dry_run: bool = False) -> list[dict]:
    results = []
    for i, a in enumerate(w.on_submit):
        name = a.name or f"{a.type}#{i + 1}"
        if not evaluate(a.when, answers):
            results.append({"name": name, "type": a.type, "ok": True, "skipped": True})
            continue
        try:
            if a.type == "command" and not allow_commands:
                raise PermissionError("command actions are disabled (set WIZARD4ALL_ALLOW_COMMANDS=1)")
            plan = PLANNERS[a.type](a, ctx, answers, conns)
            if dry_run:
                results.append({"name": name, "type": a.type, "ok": True, "dry_run": True, "plan": plan})
                continue
            detail = await EXECUTORS[a.type](a, plan, conns)
            results.append({"name": name, "type": a.type, "ok": True, "detail": detail})
        except Exception as e:  # noqa: BLE001 - report every failure to the caller
            results.append({"name": name, "type": a.type, "ok": False, "error": str(e)})
            if not a.continue_on_error:
                break
    return results
