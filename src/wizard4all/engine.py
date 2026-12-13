"""Turns a Wizard model into what a client needs, validates answers, builds template context."""
import re
from typing import Any, Optional
from .conditions import evaluate
from .i18n import tr
from .models import Wizard, Field_
from .templating import has_template, render_str, make_context


class AnswerError(Exception):
    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("; ".join(f"{k}: {v}" for k, v in errors.items()))


def _num(v):
    f = float(v)
    return int(f) if f == int(f) else f


def _option_value(f: Field_, raw: Any):
    for o in f.options:
        if str(o.value) == str(raw):
            return o.value
    raise ValueError("invalid option")


def coerce(f: Field_, raw: Any) -> Any:
    if raw is None or raw == "" or raw == []:
        return None
    t = f.type
    if t in ("number", "slider"):
        v = _num(raw)
        if f.min is not None and v < f.min:
            raise ValueError(f"min {f.min:g}")
        if f.max is not None and v > f.max:
            raise ValueError(f"max {f.max:g}")
        return v
    if t == "toggle":
        if isinstance(raw, str):
            return raw.lower() in ("1", "true", "on", "yes")
        return bool(raw)
    if t in ("select", "chips", "buttons"):
        return _option_value(f, raw)
    if t == "multichips":
        if not isinstance(raw, list):
            raise ValueError("expected a list")
        return [_option_value(f, x) for x in raw]
    s = str(raw)
    if f.min_length is not None and len(s) < f.min_length:
        raise ValueError(f"min length {f.min_length}")
    if f.max_length is not None and len(s) > f.max_length:
        raise ValueError(f"max length {f.max_length}")
    if f.pattern and not re.fullmatch(f.pattern, s):
        raise ValueError("invalid format")
    if t == "date" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        raise ValueError("invalid date")
    if t == "time" and not re.fullmatch(r"\d{2}:\d{2}(:\d{2})?", s):
        raise ValueError("invalid time")
    return s


def clean_answers(w: Wizard, raw: dict) -> dict:
    """Keeps only answers of visible steps/fields, coerces types, enforces required. Raises AnswerError."""
    out: dict[str, Any] = {}
    errors: dict[str, str] = {}
    # visibility depends on previous answers, so evaluate progressively on the raw values
    probe = {}
    for s in w.steps:
        for f in s.fields:
            if f.id in raw:
                try:
                    probe[f.id] = coerce(f, raw[f.id])
                except (ValueError, TypeError):
                    probe[f.id] = raw[f.id]
    for s in w.steps:
        if not evaluate(s.show_if, probe):
            continue
        for f in s.fields:
            if f.type == "info" or not evaluate(f.show_if, probe):
                continue
            try:
                v = coerce(f, raw.get(f.id))
            except (ValueError, TypeError) as e:
                errors[f.id] = str(e)
                continue
            if v is None:
                if f.required:
                    errors[f.id] = "required"
                continue
            out[f.id] = v
    if errors:
        raise AnswerError(errors)
    return out


def _default_for(f: Field_, ctx_fn, fetch_default) -> Any:
    dv = f.default
    if f.default_from and fetch_default:
        try:
            v = fetch_default(f.default_from)
            if v not in (None, "unknown", "unavailable"):
                dv = v
        except Exception:
            pass
    if f.default_template:
        try:
            dv = render_str(f.default_template, ctx_fn())
        except Exception:
            pass
    if dv is None:
        return None
    try:
        if f.type in ("number", "slider"):
            return _num(dv)
        if f.type == "toggle":
            return dv if isinstance(dv, bool) else str(dv).lower() in ("1", "true", "on", "yes")
        if f.type in ("select", "chips", "buttons"):
            return _option_value(f, dv)
    except (ValueError, TypeError):
        return None
    return dv


def runner_view(w: Wizard, wid: str, lang: str, tz: Optional[str], state_fn, fetch_default) -> dict:
    ctx_fn = lambda: make_context({}, tz, state_fn)

    def text(v):
        v = tr(v, lang)
        if has_template(v):
            try:
                r = render_str(v, ctx_fn())
                return "" if r is None else str(r)
            except Exception:
                return ""
        return v

    steps = []
    for s in w.steps:
        fields = []
        for f in s.fields:
            fields.append({
                "id": f.id, "type": f.type, "label": text(f.label) or ("" if f.type == "buttons" else f.id), "hint": text(f.hint),
                "placeholder": text(f.placeholder), "text": text(f.text), "required": f.required,
                "default": _default_for(f, ctx_fn, fetch_default), "min": f.min, "max": f.max,
                "step": f.step, "unit": text(f.unit), "pattern": f.pattern, "rows": f.rows,
                "options": [{"value": o.value, "label": text(o.label) or str(o.value)} for o in f.options],
                "show_if": f.show_if,
            })
        steps.append({"id": s.id, "title": text(s.title), "description": text(s.description),
                      "show_if": s.show_if, "fields": fields})
    return {
        "id": wid, "title": text(w.title), "show_title": w.show_title, "confirm": w.confirm, "emoji": w.emoji, "accent": w.accent,
        "description": text(w.description), "submit_label": text(w.submit_label),
        "done_message": text(w.done_message), "has_summary": bool(w.summary), "steps": steps,
        "finish": w.finish, "finish_url": w.finish_url or "", "finish_delay": w.finish_delay, "theme": w.theme,
    }
