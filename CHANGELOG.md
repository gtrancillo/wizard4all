# Changelog
All notable changes to this project are documented here. Format based on [Keep a Changelog](https://keepachangelog.com/), versions follow [SemVer](https://semver.org/).

## [Unreleased]
### Added
- Call history page (`/history`, also the editor's History tab): filterable table (wizard, type, result, date range,
  free text, ascending/descending date, paging) whose rows expand to show, per destination, the exact request sent
  (method, URL, headers with secrets masked, body) and the answer received (status, headers, body), plus failed reads
  of `state()`/`default_from` when a page is opened, and a **Test connections** button. `?id=<entry>` opens one entry.
- Optional confirm screen (`confirm: false`) and `buttons` field type (big option buttons).
### Changed
- `/api/wizards/{id}/submit` answers JSON 200 also when a destination fails (`ok: false`, `log_id`): proxies such as
  HA ingress or Cloudflare may replace a 5xx body with their own HTML page. Unexpected errors are JSON too.
- The runner shows the HTTP status and the start of the body when an answer is not JSON (proxy/ingress problems).
- `GET /api/admin/history` takes filters and returns `{total, wizards, kinds, items}`; `GET /api/admin/history/{id}`.
- Assets are linked with a content hash, so browsers never keep an outdated runner.

## [0.1.0] - 2026-12-11
### Added
- Wizards defined in YAML: steps, fields (`text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `date`, `time`, `info`), conditions (`show_if`), validation, live defaults, sandboxed Jinja templates, texts in several languages.
- Destinations: webhook, Home Assistant, MQTT, local command (disabled unless `WIZARD4ALL_ALLOW_COMMANDS=1`).
- Visual no-code editor (`/editor`) with a sticky live preview that follows the step you are editing (no need to click through the wizard; also summary screen and full flow), errors shown next to the preview, dry-run, drag & reorder and a YAML tab. On narrow screens the preview is a bottom panel.
- Runner UI in English and Spanish, submission history.
- Optional Home Assistant integration: sidebar panel and `wizard4all.get_url` service (not yet tested inside a real Home Assistant).
- Docker image, CI (tests, HACS, hassfest), examples `hello`, `pizza`, `survey`.
