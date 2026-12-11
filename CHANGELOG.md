# Changelog
All notable changes to this project are documented here. Format based on [Keep a Changelog](https://keepachangelog.com/), versions follow [SemVer](https://semver.org/).

## [0.1.0] - 2026-12-11
### Added
- Wizards defined in YAML: steps, fields (`text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `date`, `time`, `info`), conditions (`show_if`), validation, live defaults, sandboxed Jinja templates, texts in several languages.
- Destinations: webhook, Home Assistant, MQTT, local command (disabled unless `WIZARD4ALL_ALLOW_COMMANDS=1`).
- Visual no-code editor (`/editor`) with a sticky live preview that follows the step you are editing (no need to click through the wizard; also summary screen and full flow), errors shown next to the preview, dry-run, drag & reorder and a YAML tab. On narrow screens the preview is a bottom panel.
- Runner UI in English and Spanish, submission history.
- Optional Home Assistant integration: sidebar panel and `wizard4all.get_url` service (not yet tested inside a real Home Assistant).
- Docker image, CI (tests, HACS, hassfest), examples `hello`, `pizza`, `survey`.
