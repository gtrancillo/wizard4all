"""Texts in wizard YAML can be a plain string or a {lang: text} mapping."""
from typing import Any


def tr(value: Any, lang: str = "en") -> Any:
    if isinstance(value, dict):
        if lang in value:
            return value[lang]
        short = lang.split("-")[0]
        if short in value:
            return value[short]
        if "en" in value:
            return value["en"]
        return next(iter(value.values()), "")
    return value
