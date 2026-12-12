"""Structured conditions, evaluated identically here and in static/runner.js.

  {field: x, equals: 1}   {field: x, not_equals: 1}   {field: x, in: [1, 2]}
  {field: x, not_in: [..]} {field: x, gt: 3} {field: x, lt: 3} {field: x, truthy: true}
  {all: [cond, ...]}  {any: [cond, ...]}  {not: cond}
"""
from typing import Any

OPS = {"equals", "not_equals", "in", "not_in", "gt", "lt", "truthy"}


def validate_condition(c: Any, path: str = "show_if") -> None:
    if c is None:
        return
    if not isinstance(c, dict):
        raise ValueError(f"{path}: must be a mapping")
    if "all" in c or "any" in c:
        key = "all" if "all" in c else "any"
        if not isinstance(c[key], list) or not c[key]:
            raise ValueError(f"{path}.{key}: must be a non-empty list")
        for i, sub in enumerate(c[key]):
            validate_condition(sub, f"{path}.{key}[{i}]")
        return
    if "not" in c:
        validate_condition(c["not"], f"{path}.not")
        return
    if "field" not in c:
        raise ValueError(f"{path}: needs 'field' (or all/any/not)")
    ops = [k for k in c if k in OPS]
    if len(ops) != 1:
        raise ValueError(f"{path}: needs exactly one of {sorted(OPS)}")
    extra = set(c) - OPS - {"field"}
    if extra:
        raise ValueError(f"{path}: unknown keys {sorted(extra)}")


def _s(x: Any) -> str:
    """Canonical text of a value, identical to S() in runner.js (None→"", True→"true", 2.0→"2")."""
    if x is None:
        return ""
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (list, tuple)):          # like JS String([1, 2]) → "1,2"
        return ",".join(_s(i) for i in x)
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return str(x)


def _num(v: Any):
    if v is None or v == "" or isinstance(v, (list, dict)):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def evaluate(c: Any, answers: dict) -> bool:
    if not c:
        return True
    if "all" in c:
        return all(evaluate(s, answers) for s in c["all"])
    if "any" in c:
        return any(evaluate(s, answers) for s in c["any"])
    if "not" in c:
        return not evaluate(c["not"], answers)
    v = answers.get(c["field"])
    if "equals" in c:
        return _s(v) == _s(c["equals"])
    if "not_equals" in c:
        return _s(v) != _s(c["not_equals"])
    if "in" in c:
        return _s(v) in [_s(x) for x in c["in"]]
    if "not_in" in c:
        return _s(v) not in [_s(x) for x in c["not_in"]]
    if "gt" in c:
        a, b = _num(v), _num(c["gt"])
        return a is not None and b is not None and a > b
    if "lt" in c:
        a, b = _num(v), _num(c["lt"])
        return a is not None and b is not None and a < b
    if "truthy" in c:
        return bool(v) == bool(c["truthy"])
    return True
