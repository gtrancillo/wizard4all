"""history.jsonl: one JSON line per call (submit, failed page load, connection test), read back by the history page."""
import json
import pathlib
import threading
import time
import uuid
from typing import Any, Optional

MAX_BYTES = 5_000_000      # past this size the file is trimmed to its newest KEEP lines
KEEP = 2000


class Journal:
    def __init__(self, path: pathlib.Path):
        self.path = path
        self.lock = threading.Lock()

    def add(self, entry: dict) -> dict:
        entry = {"id": uuid.uuid4().hex[:12], "ts": time.time(), **entry}
        line = json.dumps(entry, ensure_ascii=False, default=str) + "\n"
        with self.lock:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(line)
            if self.path.stat().st_size > MAX_BYTES:
                lines = self.path.read_text(encoding="utf-8").splitlines(keepends=True)[-KEEP:]
                self.path.write_text("".join(lines), encoding="utf-8")
        return entry

    def all(self) -> list[dict]:
        if not self.path.is_file():
            return []
        out = []
        for n, line in enumerate(self.path.read_text(encoding="utf-8").splitlines()):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            e.setdefault("id", f"line{n + 1}")        # entries written before ids existed
            e.setdefault("kind", "submit")
            out.append(e)
        return out

    def get(self, entry_id: str) -> Optional[dict]:
        return next((e for e in self.all() if e["id"] == entry_id), None)

    def query(self, wizard: str = "", kind: str = "", result: str = "", q: str = "", since: float = 0,
              until: float = 0, order: str = "desc", limit: int = 50, offset: int = 0) -> dict:
        items = self.all()
        wizards = sorted({e.get("wizard") for e in items if e.get("wizard")})
        kinds = sorted({e["kind"] for e in items})
        if wizard:
            items = [e for e in items if e.get("wizard") == wizard]
        if kind:
            items = [e for e in items if e["kind"] == kind]
        if result in ("ok", "error"):
            items = [e for e in items if bool(e.get("ok")) == (result == "ok")]
        if since:
            items = [e for e in items if e.get("ts", 0) >= since]
        if until:
            items = [e for e in items if e.get("ts", 0) < until]
        if q:
            ql = q.lower()
            items = [e for e in items if ql in json.dumps(e, ensure_ascii=False, default=str).lower()]
        items.sort(key=lambda e: e.get("ts", 0), reverse=order != "asc")
        page = items[offset:offset + limit]
        return {"total": len(items), "wizards": wizards, "kinds": kinds, "items": [row(e) for e in page]}


def row(e: dict) -> dict:
    """Table row: the entry without the heavy parts."""
    results = e.get("results") or []
    first_err = e.get("error") or next((f"{r.get('name')}: {r.get('error')}" for r in results if not r.get("ok")), "")
    if not first_err and e.get("checks"):
        bad = [c for c in e["checks"] if not c.get("ok")] or e["checks"]
        first_err = "; ".join(f"{c.get('connection')}: " + (c.get("error") or f"HTTP {c.get('status')}") for c in bad)
    if not first_err and e.get("reads"):
        first_err = "; ".join(r.get("error", "")[:80] for r in e["reads"][:2])
    return {"id": e["id"], "ts": e.get("ts"), "kind": e["kind"], "wizard": e.get("wizard", ""), "ok": bool(e.get("ok")),
            "ms": e.get("ms"), "actions": len([r for r in results if not r.get("skipped")]),
            "info": first_err or e.get("summary") or ", ".join(r.get("detail", "") for r in results if r.get("detail")),
            }


def public_results(results: list[dict]) -> list[dict]:
    """What the browser of the person answering gets back: no traces (URLs, headers, bodies stay in the history)."""
    return [{k: v for k, v in r.items() if k not in ("trace", "plan")} for r in results]


def describe(e: Any) -> str:
    return f"{type(e).__name__}: {e}"
