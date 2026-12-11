# Contributing
Thanks for helping! Small, focused pull requests are easiest to review.

```bash
pip install -e ".[dev]"
pytest -q                                   # needs Node.js for the JavaScript syntax check
wizard4all serve --data examples/data       # http://localhost:8099  (editor: /editor)
```
- Keep the core independent of any platform: Home Assistant-specific code lives only in `connections.py`, `actions/homeassistant.py` and `custom_components/`.
- `conditions.py` and `static/runner.js` (`cond()`) must behave identically.
- When the schema in `models.py` changes, update `docs/yaml-reference.md` and the editor.
- Never commit tokens. Secrets go in environment variables referenced as `${VAR}` in `config.yaml`.
