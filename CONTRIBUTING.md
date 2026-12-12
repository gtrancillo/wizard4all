# Contributing

🇪🇸 *Contribuciones bienvenidas: los issues y pull requests pueden escribirse en español o en inglés.*

Thanks for helping! Small, focused pull requests are easiest to review.

```bash
pip install -e ".[dev]"
pytest -q                                   # server, API, conditions, JavaScript checks (needs Node.js)
pip install playwright                      # optional: browser tests of the editor run when Chromium is available
wizard4all serve --data examples/data       # http://localhost:8099  (editor: /editor, history: /history)
```
Home Assistant integration (`custom_components/wizard4all`), tested against a real HA core (Python 3.13):
```bash
pip install pytest-homeassistant-custom-component home-assistant-frontend
pytest -q tests_ha
```

Rules of the code base:
- Keep the core independent of any platform: Home Assistant-specific code lives only in `connections.py`,
  `actions/homeassistant.py` and `custom_components/`.
- `conditions.py` and `static/runner.js` (`cond()`) must behave identically: `test_conditions_python_and_js_agree`
  checks it, add cases there when you touch either.
- When the schema in `models.py` changes, update `docs/yaml-reference.md`, `docs/es/yaml-reference.md` and the editor.
- Documentation is bilingual: update the English page and its Spanish twin under `docs/es/`.
- Never commit tokens or personal configurations. Secrets go in environment variables referenced as `${VAR}` in
  `config.yaml`; `/data/` and `private/` are git-ignored for local setups.
