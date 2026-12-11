# Wizard4All — project notes for Claude Code
Owner: Gonzalo Trancillo (GitHub: gtrancillo). Reply to the user in Spanish. Name: Wizard4All → dist/CLI/package/HA domain `wizard4all`, JS global `Wizard4All`, env vars `WIZARD4ALL_*` (the first working name "Wizardry" was taken on PyPI).
Standalone Python app (FastAPI) that renders YAML-defined wizards and posts the answers to configurable destinations.
**Core must stay platform-independent**: nothing Home Assistant-specific outside `connections.py`, `actions/homeassistant.py`
and `custom_components/`.

- `src/wizard4all/models.py` schema (pydantic, `extra="forbid"`) → update docs/yaml-reference.md and the editor when it changes.
- `conditions.py` and `static/runner.js: cond()` must stay semantically identical (tested only on the Python side).
- `engine.py` view/validation, `templating.py` (sandboxed Jinja; single `{{ }}` keeps native types), `actions/*` destinations.
- UI: `static/runner.js` (shared by runner and editor preview), `static/editor.js` (no framework, JSON model + data-p paths).
- Run: `pip install -e .[dev] && pytest -q && wizard4all serve --data examples/data`.
- Browser test helper idea: playwright against `wizard4all serve` (see git history / tests if added).
- User language: Spanish/English; docs are bilingual where short. Don't commit tokens; secrets via env.
