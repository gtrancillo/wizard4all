import os
import re
import pathlib
from typing import Any
import yaml
from pydantic import ValidationError
from .models import Config, Wizard, SLUG_RE

_ENV = re.compile(r"\$\{([A-Z0-9_]+)(?::-(.*?))?\}")


def expand_env(obj: Any) -> Any:
    """${VAR} and ${VAR:-default} inside strings of config.yaml (keeps secrets out of files)."""
    if isinstance(obj, str):
        return _ENV.sub(lambda m: os.environ.get(m.group(1), m.group(2) or ""), obj)
    if isinstance(obj, dict):
        return {k: expand_env(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [expand_env(v) for v in obj]
    return obj


def load_config(path: pathlib.Path) -> Config:
    if not path.is_file():
        return Config()
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return Config.model_validate(expand_env(raw))


def format_errors(e: ValidationError) -> list[dict]:
    out = []
    for err in e.errors():
        loc = ".".join(str(p) for p in err["loc"])
        out.append({"path": loc, "message": err["msg"].replace("Value error, ", "")})
    return out


class WizardStore:
    """Wizards live as <dir>/<slug>.yaml and are re-read on every request."""

    def __init__(self, directory: pathlib.Path):
        self.dir = directory
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, wid: str) -> pathlib.Path:
        if not SLUG_RE.match(wid):
            raise KeyError(wid)
        return self.dir / f"{wid}.yaml"

    def ids(self) -> list[str]:
        return sorted(p.stem for p in self.dir.glob("*.yaml") if SLUG_RE.match(p.stem))

    def read_text(self, wid: str) -> str:
        p = self.path(wid)
        if not p.is_file():
            raise KeyError(wid)
        return p.read_text(encoding="utf-8")

    def load(self, wid: str) -> Wizard:
        return Wizard.model_validate(yaml.safe_load(self.read_text(wid)) or {})

    def save_text(self, wid: str, text: str) -> None:
        self.path(wid).write_text(text, encoding="utf-8")

    def delete(self, wid: str) -> None:
        p = self.path(wid)
        if not p.is_file():
            raise KeyError(wid)
        p.unlink()


def dump_yaml(model: dict) -> str:
    return yaml.safe_dump(model, allow_unicode=True, sort_keys=False, width=100, default_flow_style=False)
