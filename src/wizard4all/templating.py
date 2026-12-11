"""Jinja templating (sandboxed). A string that is exactly one {{ expression }} keeps its native type."""
import re
import time
from datetime import datetime, timedelta
from typing import Any, Callable, Optional
from zoneinfo import ZoneInfo
from jinja2.sandbox import SandboxedEnvironment

_ENV = SandboxedEnvironment(autoescape=False)
_SINGLE = re.compile(r"^\s*\{\{(?!.*\{\{)(.*?)\}\}\s*$", re.S)


def make_context(answers: dict, tz: Optional[str] = None, state_fn: Optional[Callable] = None,
                 extra: Optional[dict] = None) -> dict:
    zone = ZoneInfo(tz) if tz else None
    ctx = {
        "answers": answers,
        "now": lambda: datetime.now(zone),
        "timedelta": timedelta,
        "state": state_fn or (lambda *a, **k: None),
    }
    ctx.update(answers)
    if extra:
        ctx.update(extra)
    return ctx


def has_template(s: Any) -> bool:
    return isinstance(s, str) and ("{{" in s or "{%" in s)


def render_str(s: str, ctx: dict) -> Any:
    if not has_template(s):
        return s
    m = _SINGLE.match(s)
    if m:
        return _ENV.compile_expression(m.group(1).strip(), undefined_to_none=True)(**ctx)
    return _ENV.from_string(s).render(**ctx).strip()


def render(obj: Any, ctx: dict) -> Any:
    """Recursively render every string in dicts/lists."""
    if isinstance(obj, str):
        return render_str(obj, ctx)
    if isinstance(obj, dict):
        return {k: render(v, ctx) for k, v in obj.items()}
    if isinstance(obj, list):
        return [render(v, ctx) for v in obj]
    return obj


class StateCache:
    """Tiny TTL cache for state() lookups made while rendering."""
    def __init__(self, ttl: float = 3.0):
        self.ttl, self.data = ttl, {}

    def get(self, key, loader):
        now = time.monotonic()
        hit = self.data.get(key)
        if hit and now - hit[0] < self.ttl:
            return hit[1]
        val = loader()
        self.data[key] = (now, val)
        return val
